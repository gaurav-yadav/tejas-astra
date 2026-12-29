"""Reopen a V86 candidate. The reference aircraft and shared evidence stay read-only."""
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import sys

import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import assemble_detail as make
import vista
from assemble_detail import spec,trim,require,digest,scratch
from verify_station import c08,audit,assemble,appearance_guard,clearances,sightlines
from clearances import bonds,contacts,Vector
from assemble_cabin import C11


def curves(scene,modified):
    """Check splines and casing paths as well as meshes. Expect two small radius changes."""
    result={}
    for obj in sorted(scene.objects,key=lambda o:o.name):
        if obj.type!='CURVE':
            continue
        c=obj.data
        runs=[]
        for spline in c.splines:
            points=[[list(p.co),p.tilt,p.radius] for p in spline.points]
            handles=[[list(p.co),list(p.handle_left),list(p.handle_right),p.tilt,p.radius]
                     for p in spline.bezier_points]
            if obj.name in spec.PIPING:
                require(len(c.splines)==1 and len(points)==3 and not handles and
                        abs(points[1][2]-(spec.TAPER if modified else 1))<1.e-6,obj.name)
                points[1][2]=1.
            runs.append([spline.type,spline.use_cyclic_u,spline.resolution_u,points,handles])
        result[obj.name]=[c.bevel_depth,c.bevel_resolution,c.resolution_u,c.dimensions,runs]
    require(set(spec.PIPING)<=result.keys(),'piping')
    return dict(count=len(result),normalised=c08.md(result))


def case_neighbors(scene):
    """Compare nearby evaluated surfaces including the cushions and curved trim."""
    scene.frame_set(1)
    graph=bpy.context.evaluated_depsgraph_get()
    local=scene.objects['TJ • Root'].matrix_world.inverted()
    cases={key:contacts.surface(scene.objects[key].evaluated_get(graph),local)
           for key in spec.HOUSINGS+spec.SOFT}
    seat_faces={key:[t.polygon_index for t in scene.objects[key].evaluated_get(graph).data.loop_triangles]
                for key in spec.PADS}
    observed={key:{} for key in cases}
    for ref in scene.objects:
        if ref.type not in ('MESH','CURVE') or ref.hide_render:
            continue
        obj=ref.evaluated_get(graph)
        transform=local@obj.matrix_world
        box=contacts.bounds([transform@Vector(v) for v in obj.bound_box])
        near={k:bvh for k,(bounds,bvh) in cases.items()
              if ref.name!=k and contacts.overlaps(box,bounds)}
        if not near:
            continue
        mesh=obj.to_mesh()
        try:
            if not mesh or not mesh.loop_triangles:
                continue
            points=[transform@v.co for v in mesh.vertices]
            other=bonds.tree(points,[tuple(t.vertices) for t in mesh.loop_triangles])
            for key,target in near.items():
                crossings=sorted(target.overlap(other))
                if crossings:
                    if key in spec.PADS and ref.name=='SM_TJ_Cushion':
                        # The same planar end caps get a different triangulation on
                        # the two tapered pads. Require the same parent face pairs.
                        faces=sorted({(seat_faces[key][i],mesh.loop_triangles[j].polygon_index)
                                      for i,j in crossings})
                        observed[key][ref.name]=dict(pairs=len(faces),polygons=c08.md(faces))
                    else:
                        observed[key][ref.name]=dict(pairs=len(crossings),triangles=c08.md(crossings))
        finally:
            obj.to_mesh_clear()
    require(all(observed.values()),'detached casings')
    return observed


def retained(data):
    protected={}
    for family,keys in spec.FILES.items():
        dim=640 if family=='C11' else 2048
        keep=np.ones((dim,dim),dtype=bool)
        regions={}
        for kind,tag,x,y,w,h in data['tiles'][family]:
            name='wall:'+tag if kind=='wall' else tag or kind
            if name not in spec.AREAS[family]:
                continue
            require(keep[y:y+h,x:x+w].all(),name)
            keep[y:y+h,x:x+w]=False
            regions[name]=(y,x,h,w)
        require(set(regions)==set(spec.AREAS[family]) and
                keep.sum()==data['sheets'][family]['outside'],family+' coverage')
        buf=np.empty((dim,dim,4),dtype=np.float32)
        for key in keys:
            img=bpy.data.images[key+'.png']
            require(img.packed_file and len(img.pixels)==buf.size,(key,'dimensions'))
            img.pixels.foreach_get(buf.ravel())
            page=buf[::-1]
            mask=np.broadcast_to(keep[:,:,None],page.shape).copy()
            mask[...,3]=True
            if key=='tj_c09_surface':
                mask[...,2]=True
                for name,(y,x,h,w) in regions.items():
                    if name!='pan' and not name.startswith('bolster:'):
                        mask[y:y+h,x:x+w,0]=True
                    if name.startswith('lap:'):
                        mask[y:y+h,x:x+w,1]=True
            if key=='tj_c11_surface':
                mask[...,(0,2)]=True
            if key=='tj_c11_trim':
                mask[:]=True
            protected[key]=sha256(page[mask].tobytes()).hexdigest()
    return protected


def verify_parts(scene,tiles,maps):
    controls,lower,seat,cloth=spec.parts()
    shapes=spec.patches(controls,seat,cloth)
    active=controls.tiles()
    current=dict(files=maps['C08'],size=2048,tiles=[row for row in tiles['C08'] if tuple(row[:2]) in active])
    with patch.object(spec.station.forms,'controls',return_value=controls):
        panel=c08.check_asset(scene,current)
    case=audit.check_parts(scene,seat,dict(tiles=tiles['C10'],size=1024,files=maps['C10']),trim.C10)
    used=[row for row in tiles['C09'] if tuple(row[:2]) in cloth.tiles()]
    pads=audit.check_parts(scene,cloth,dict(tiles=used,size=2048,files=maps['C09']))
    audit.surfaces(dict(size=C11.size,files=maps['C11']),C11)
    records={}
    for name,shape in shapes.items():
        if name in spec.FITTINGS:
            key=name.removeprefix(spec.station.forms.PREFIX)
            records[name]=dict(panel[key],atlas='C08',motion='fixed')
            require([p.use_smooth for p in scene.objects[name].data.polygons]==shape.smooth,
                    name+' smooth faces')
        elif name in spec.SOFT:
            records[name]=dict(pads[name],atlas='C09')
        else:
            records[name]=dict(case[name],atlas='C10')
    all_parts={spec.station.forms.PREFIX+k:part for k,part in controls.parts.items()}
    all_parts.update(lower.parts)
    joined=clearances.joined(scene,all_parts)
    neighbors=clearances.neighbors(scene,all_parts)
    anchors={side:(['SM_TJ_Headrest','SM_TJ_Seat','SM_TJ_In_TrimPanel_'+side,'SM_TJ_Backrest',
                'SM_TJ_ShoulderPad_'+side],['SM_TJ_SeatSide_'+side]) for side in 'LR'}
    with patch.object(bonds,'GROUPS',anchors):
        joined['cases']=bonds.attached(scene,{k:shapes[k] for k in spec.HOUSINGS})
    pads={side:(['SM_TJ_Seat','SM_TJ_Cushion'],['SM_TJ_Bolster_'+side,'SM_TJ_In_SideHem_'+side])
          for side in 'LR'}
    with patch.object(bonds,'GROUPS',pads):
        joined['bolsters']=bonds.attached(scene,cloth.parts)
    return records,joined,neighbors,shapes


def same_view_targets(before,now):
    """The updated shelf and bolster silhouettes change which parts are visible."""
    old,new=before['framing'],now['framing']
    require(now==dict(before,framing=new),'studio response')
    a,b=old['first_hits'],new['first_hits']
    require(old['grid']==new['grid']==[80,45] and a.keys()==b.keys(),'inspection views')
    print('Visibility deltas',[(view,k,v,b[view][k]) for view in a for k,v in a[view].items()
                                if v!=b[view][k]],flush=True)
    for view,values in a.items():
        require(values.keys()==b[view].keys(),view+' targets')
        for name,expected in values.items():
            hits=b[view][name]
            if hits!=expected:
                print('Changed visible area',view,name,expected,hits)
                # Exposure can only improve at the two views previously
                # blocked by the cushion. Only the sloped shelf may shrink.
                near=(view,name) in (('Look down','PowerGrip'),('Right rail','AftBank_R'))
                panels=(view,name) in (('Right console','SidePanel_R'),('Throttle grip','SidePanel_L'))
                require((near and hits>expected) or panels,(view,name,expected,hits))
                require(.90*expected<=hits<=1.10*expected,(view,name,expected,hits))


def main():
    trial,folder,trace,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    initial=scratch(bpy.data.filepath)
    require(bpy.app.background and digest(initial)==assemble.V80 and trial.suffix=='.blend' and
            trial.stat().st_nlink==1 and out.parent.is_dir() and out.suffix=='.json' and
            not out.exists() and not out.is_symlink(),'fresh report and separate study copies')
    prior=make.saved()
    require(digest(trace)==prior['studio']['input_sha256'],'input cases')
    data=make.plans(folder,prior)
    maps={k:dict(m) for k,m in prior['maps'].items()}
    changed=[]
    for family,entry in data['sheets'].items():
        for key,value in entry['files'].items():
            if maps[family][key]!=value:
                changed.append(key+'.png')
                maps[family][key]=value
    require(len(changed)==4,'paint count')
    args=spec.MESHES,tuple(changed)
    result=dict(aircraft_sha256=digest(trial),v85=spec.V85,blender=bpy.app.version_string,
                **{k:prior[k] for k in ('v84','v83','v82','v81','v80','phase7','approval')})
    parent=c08.open_copy(spec.SOURCE)
    inherited,old_shaders,before=audit.inventory(parent,*args)
    old_curves=curves(parent,False)
    original=retained(data)
    old_case=case_neighbors(parent)
    old_gaps=sightlines.from_scene(parent)
    views=spec.PARENT.parent/'cockpit-12/captures.json'
    old_view=vista.visible(parent,views)
    scene=c08.open_copy(trial)
    require(make.TITLE in bpy.data.texts and all(scene.get(key+' revision')=='V86' and
            scene.get(key+' parent')==spec.V85 for key in ('C17','C18')),'metadata')
    for rev,labels in enumerate((('C08',),('C09',),('C10','C11'),('C12','C13'),
                                ('C14','C15')),start=81):
        parent='phase7' if rev==81 else f'v{rev-1}'
        for code in labels:
            require(scene.get(code+' revision')==f'V{rev}'
                    and scene.get(code+' parent')==result[parent],code)
    current,shaders,after=audit.inventory(scene,*args)
    require(current==inherited,('inherited data',[k for k in current if current[k]!=inherited[k]]))
    require(old_curves==curves(scene,True),'curve drift')
    require(len(c08.packed())==prior['packed_images']==inherited['images']+4,'images')
    require(retained(data)==original,'protected pixels')
    updated=case_neighbors(scene)
    for key,items in updated.items():
        require(items==old_case[key],(key,'casing contact changes',
                [name for name in set(items)|set(old_case[key])
                 if items.get(name)!=old_case[key].get(name)]))
    result['case_neighbors']=updated
    result.update(inherited=inherited,shaders=appearance_guard.verify(old_shaders,shaders),
                  curves=dict(old_curves,tapered=spec.PIPING,middle=spec.TAPER),
                  triangles=dict(before=before,after=after),packed_images=len(c08.packed()),
                  maps=maps,regions=dict(sheets=data['sheets'],protected=original,rgb=spec.RGB))
    result['parts'],result['joins'],result['neighbors'],shapes=verify_parts(scene,data['tiles'],maps)
    require(result['neighbors']==prior['neighbors'],'station contacts')
    print('V86 checked parts and adjacent surfaces',flush=True)
    new=sightlines.from_scene(scene)
    require(all(item['gap_px']>0 for group in new.values() for side in group.values()
                for item in side.values()),('sightlines',new))
    result['sightlines']=dict(before=old_gaps,after=new,size=[3440,1440],frame=1,
                              source=digest(sightlines.SOURCE))
    revised=vista.visible(scene,views)
    vista.compare(old_view,revised)
    result['banks']=dict(before=old_view,after=revised)
    result['centre']=audit.contact.centre_sweep(scene,15)
    result['throttle']=c08.sweep(scene)
    result['canopy']=clearances.canopy(scene,shapes)
    result['studio']=c08.controls(scene,trace,out.parent)
    normal=json.loads(json.dumps(result,sort_keys=True,allow_nan=False))
    same_view_targets(prior['studio'],normal['studio'])
    for key in ('throttle','centre'):
        require(normal[key]==prior[key],key+' replay')
    require(digest(spec.SOURCE)==spec.V85 and digest(initial)==digest(assemble.MASTER)==assemble.V80
            and digest(trial)==result['aircraft_sha256'],'source changed')
    with out.open('x',encoding='utf8') as f:
        json.dump(normal,f,indent=2,allow_nan=False)
        f.write('\n')
    print('V86 saved-file checks passed',len(shapes),'revised meshes')


if __name__=='__main__':
    main()
