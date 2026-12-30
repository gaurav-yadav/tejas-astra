"""Reopen the whole deck revision and compare it to the unmodified V91."""
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import sys

import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import build_deck as build
from build_deck import spec,require,scratch,digest
import key_view
from check_sight import earlier,c08,audit,assemble,appearance_guard,clearances,sightlines,support
import build_arch


def outside():
    # Compare the actual Blender pixels across the two independently opened
    # aircraft. Exclude just the one region and its nine-texel bleed.
    _,_,x,y,w,h=spec.tips.TILE
    pad=spec.PAD
    mask=np.ones((2048,2048),bool)
    mask[y-pad:y+h+pad,x-pad:x+w+pad]=False
    require(int(mask.sum())==2048**2-144**2,'reserved area')
    result={}
    pixels=np.empty((2048,2048,4),np.float32)
    for key in spec.FILES:
        im=bpy.data.images[key+'.png']
        require(im.packed_file and len(im.pixels)==pixels.size,key)
        im.pixels.foreach_get(pixels.ravel())
        result[key]=sha256(pixels[::-1][mask].tobytes()).hexdigest()
    return result


def retain(scene,bank):
    # Both decks must keep topology and shading. Only the upper left
    # fitting can move. Only the paired facet UVs of nine caps can change.
    edited={f for pair in spec.tips.indices(bank) for f in pair}
    result={}
    for name in spec.NAMES:
        m=scene.objects[name].data
        left=name==key_view.DECK
        keep=spec.port_fit.FIRST if left else len(m.vertices)
        layer=m.uv_layers.active
        result[name]=c08.md(dict(
            vertices=[tuple(v.co) for v in m.vertices if v.index<keep],
            faces=[(tuple(f.vertices),f.use_smooth) for f in m.polygons],
            uvs=[tuple(layer.data[i].uv) for f in m.polygons if left or f.index not in edited
                 for i in f.loop_indices]))
    return result


def parts(scene,data):
    controls,lower=spec.parts()
    atlas=[r for r in data['extended'] if tuple(r[:2]) in controls.tiles()]
    with patch.object(spec.prior.seat.station.forms,'controls',return_value=controls):
        rows=c08.check_asset(scene,dict(size=2048,tiles=atlas,files=data['files']))
    items={spec.P+k:s for k,s in controls.parts.items()}
    items.update(lower.parts)
    active={}
    for name in spec.NAMES:
        require([p.use_smooth for p in scene.objects[name].data.polygons]==items[name].smooth,name)
        active[name]=dict(rows[name.removeprefix(spec.P)],atlas='C08',motion='fixed')
    return active,clearances.joined(scene,items),clearances.neighbors(scene,items)


def visible(old,new):
    require(new==dict(old,framing=new['framing']),'input or displays')
    a,b=(d['framing']['first_hits'] for d in (old,new))
    require(a.keys()==b.keys() and new['framing']['grid']==old['framing']['grid'],'poses')
    changes={}
    for view,counts in a.items():
        require(b[view].keys()==counts.keys(),view)
        for name,hits in counts.items():
            new_hits=b[view][name]
            if new_hits==hits:
                continue
            print('Changed samples',view,name,hits,new_hits,flush=True)
            # The old group includes the removed portion of the upright.
            # Check its six key faces independently of this coarse grid.
            require(name in ('SidePanel_L','RailInsert_L') and new_hits>=hits*.90,
                    ('inspect frame',view,name,hits,new_hits))
            changes.setdefault(view,{})[name]=[hits,new_hits]
    return changes


def main():
    trial,folder,trace,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    initial=scratch(bpy.data.filepath)
    require(bpy.app.background and '--disable-autoexec' in sys.argv and
            digest(initial)==assemble.V80 and trial.suffix=='.blend' and
            trial.stat().st_nlink==1 and out.parent.is_dir() and out.suffix=='.json' and
            not out.exists() and not out.is_symlink(),'isolated inputs and new report')
    prior=spec.source()
    require(digest(spec.SOURCE)==spec.V91 and digest(trace)==prior['studio']['input_sha256'],'inputs')
    data=build.read(folder)
    items=spec.prior.parts()[0].parts
    left=items[spec.port_fit.NAME]
    bank=items[spec.tips.NAME]
    parent=c08.open_copy(spec.SOURCE)
    changes=spec.NAMES,tuple(key+'.png' for key in spec.FILES)
    inherited,graphs,before=audit.inventory(parent,*changes)
    base=sightlines.from_scene(parent)
    require(base==prior['sightlines']['after'],'V91 frame')
    curves=earlier.curves(parent,True)
    seat=support.observed(parent)
    edges=retain(parent,bank)
    pixels=outside()
    old=key_view.probe(parent,left)
    trial_hash=digest(trial)
    scene=c08.open_copy(trial)
    require(build.TITLE in bpy.data.texts and scene.get('C08 appearance')==spec.APPROVED==prior['approval'],
            'revision or approval')
    result=dict(aircraft_sha256=trial_hash,v91=spec.V91,blender=bpy.app.version_string,
                **{k:prior[k] for k in ('v90','v89','v88','v87','v86','v85','v84','v83','v82','v81',
                                         'v80','phase7','approval','curves')})
    for rev,labels in enumerate((('C08',),('C09',),('C10','C11'),('C12','C13'),('C14','C15'),
                                 ('C17','C18'),('C19','C20'),('C21','C22'),('C23','C24'),
                                 ('C25','C26'),('C27','C28'),('C29','C30')),start=81):
        ancestor='phase7' if rev==81 else f'v{rev-1}'
        for code in labels:
            require(scene.get(code+' revision')==f'V{rev}' and
                    scene.get(code+' parent')==result[ancestor],code)
    frozen,new_graphs,after=audit.inventory(scene,*changes)
    require(frozen==inherited,('inherited changes',[k for k in frozen if frozen[k]!=inherited[k]]))
    require(earlier.curves(scene,True)==curves and support.observed(scene)==seat,'seat change')
    build_arch.signature(scene.objects[spec.prior.prior.PART])
    require(len(c08.packed())==prior['packed_images']==inherited['images']+3,'packed images')
    require(outside()==pixels and edges==retain(scene,bank),'other artwork or geometry')
    require(before==after and before['scene_mesh_sum']==prior['triangles']['after']['scene_mesh_sum'],
            'changed triangle count')
    result.update(inherited=frozen,shaders=appearance_guard.verify(graphs,new_graphs),
                  triangles=dict(before=before,after=after),packed_images=len(c08.packed()),
                  maps=dict(prior['maps'],C08=data['files']),controls_uv=spec.layout_hash(),retained=edges,
                  regions=dict(original=prior['maps'],protected=pixels,marks=data['marks'],
                               pixels=data['pixels'],tiles=spec.TILES,rgb=data['rgb']))
    result['parts'],result['joins'],result['neighbors']=parts(scene,data)
    require(result['neighbors']==prior['neighbors'],'deck contacts')
    result['keys']=key_view.compare(old,key_view.probe(scene,left))
    current=sightlines.from_scene(scene)
    require(current==base,'display projection')
    result['sightlines']=dict(prior['sightlines'],before=base,after=current)
    result['centre']=audit.contact.centre_sweep(scene,15)
    result['throttle']=c08.sweep(scene)
    result['canopy']=clearances.canopy(scene,spec.NAMES+(spec.prior.seat.station.POWER,))
    result['studio']=c08.controls(scene,trace,out.parent)
    normal=json.loads(json.dumps(result,sort_keys=True,allow_nan=False))
    for key in ('centre','throttle'):
        require(normal[key]==prior[key],('motion',key))
    normal['changes_by_view']=visible(prior['studio'],normal['studio'])
    require(digest(spec.SOURCE)==spec.V91 and digest(initial)==digest(assemble.MASTER)==assemble.V80
            and digest(trial)==trial_hash,'source change')
    with out.open('x',encoding='utf8') as stream:
        json.dump(normal,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print('PASS V92 saved deck geometry, control surfaces, key visibility and satin tips')


if __name__=='__main__':
    main()
