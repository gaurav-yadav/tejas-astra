"""Compare the reopened V91 with the complete V90 and test the original animation."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import build_sight as build
import dial_view as dial
from build_sight import spec,require,scratch,digest
from check_relief import earlier,c08,audit,assemble,appearance_guard,clearances,sightlines,support
import build_arch


def parts(scene,prior):
    controls,lower,cloth=spec.parts()
    tiles=[r for r in spec.prior.previous.layout() if tuple(r[:2]) in controls.tiles()]
    used=[r for r in spec.lower_tiles() if tuple(r[:2]) in cloth.tiles()]
    with patch.object(spec.seat.station.forms,'controls',return_value=controls):
        base=c08.check_asset(scene,dict(size=2048,tiles=tiles,files=prior['maps']['C08']))
    reports=audit.check_parts(scene,cloth,dict(size=2048,tiles=used,files=prior['maps']['C09']))
    records={k:dict(report,atlas='C09') for k,report in reports.items()}
    for key in spec.WELLS:
        name=key.removeprefix(spec.P)
        require([p.use_smooth for p in scene.objects[key].data.polygons]==controls.parts[name].smooth,key)
        records[key]=dict(base[name],atlas='C08',motion='fixed')
    all_parts={spec.P+k:part for k,part in controls.parts.items()}
    all_parts.update(lower.parts)
    joined=clearances.joined(scene,all_parts)
    neighbors=clearances.neighbors(scene,all_parts)
    pads={'R':(['SM_TJ_Seat','SM_TJ_Cushion'],list(spec.profile.SOFT))}
    with patch.object(earlier.bonds,'GROUPS',pads):
        joined['bolster']=earlier.bonds.attached(scene,cloth.parts)
    return records,joined,neighbors


def signature(scene):
    """Keep all UV coordinates, smoothing and sharp edges on the two soft surfaces."""
    result={}
    for name in spec.profile.SOFT:
        mesh=scene.objects[name].data
        result[name]=c08.md(dict(polygons=[(tuple(f.vertices),f.use_smooth) for f in mesh.polygons],
                                 edges=[(tuple(e.vertices),e.use_edge_sharp) for e in mesh.edges],
                                 uvs=[tuple(p.uv) for p in mesh.uv_layers.active.data]))
    return result

def view_targets(old,new):
    require(new==dict(old,framing=new['framing']),'studio controls')
    a,b=(d['framing']['first_hits'] for d in (old,new))
    require(a.keys()==b.keys() and new['framing']['grid']==old['framing']['grid'],'cameras')
    for view,group in a.items():
        require(group.keys()==b[view].keys(),view)
        for target,hits in group.items():
            count=b[view][target]
            if hits!=count:
                print('Visible samples',view,target,hits,count,flush=True)
                require(target in ('AftBank_R','Footwell_L','Footwell_R','RailInsert_R') and count>hits,
                        ('control obstruction',view,target,hits,count))


def main():
    trial,trace,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    initial=scratch(bpy.data.filepath)
    require(bpy.app.background and '--disable-autoexec' in sys.argv and
            digest(initial)==assemble.V80 and trial.suffix=='.blend' and
            trial.stat().st_nlink==1 and out.parent.is_dir() and out.suffix=='.json' and
            not out.exists() and not out.is_symlink(),'isolated inputs and new report')
    prior=spec.source()
    require(digest(spec.SOURCE)==spec.V90 and digest(trace)==prior['studio']['input_sha256'],'inputs')
    bank=spec.prior.previous.parts()[0].parts['AftBank_R']
    parent=c08.open_copy(spec.SOURCE)
    inherited,graphs,before=audit.inventory(parent,spec.NAMES,())
    base=sightlines.from_scene(parent)
    require(base==prior['sightlines']['after'],'V90 sightlines')
    curves=earlier.curves(parent,True)
    seat=support.observed(parent)
    case=earlier.case_neighbors(parent)
    soft=signature(parent)
    old=dial.observe(parent,bank)
    trial_hash=digest(trial)
    scene=c08.open_copy(trial)
    require(build.TITLE in bpy.data.texts,'assembly notes')
    require(scene.get('C08 appearance')==spec.APPROVED==prior['approval'],'front panel approval')
    result=dict(aircraft_sha256=trial_hash,v90=spec.V90,blender=bpy.app.version_string,
                **{key:prior[key] for key in ('v89','v88','v87','v86','v85','v84','v83','v82',
                                               'v81','v80','phase7','approval','maps','curves','controls_uv')})
    for rev,labels in enumerate((('C08',),('C09',),('C10','C11'),('C12','C13'),('C14','C15'),
                                 ('C17','C18'),('C19','C20'),('C21','C22'),('C23','C24'),
                                 ('C25','C26'),('C27','C28')),start=81):
        ancestor='phase7' if rev==81 else f'v{rev-1}'
        for code in labels:
            require(scene.get(code+' revision')==f'V{rev}' and
                    scene.get(code+' parent')==result[ancestor],code)
    frozen,new_graphs,after=audit.inventory(scene,spec.NAMES,())
    require(frozen==inherited,('inherited changes',[k for k in frozen if frozen[k]!=inherited[k]]))
    require(earlier.curves(scene,True)==curves and support.observed(scene)==seat,'seat change')
    build_arch.signature(scene.objects[spec.prior.PART])
    require(len(c08.packed())==prior['packed_images']==inherited['images'],'packed images')
    result.update(inherited=frozen,shaders=appearance_guard.verify(graphs,new_graphs),
                  triangles=dict(before=before,after=after),packed_images=len(c08.packed()))
    require(after['scene_mesh_sum']-before['scene_mesh_sum']==after['stations']-before['stations']==352,
            'unexpected geometry outside the pedal shoulders')
    require(soft==signature(scene),'bolster UVs, smoothing or topology')
    result['soft_surfaces']=soft
    result['parts'],result['joins'],result['neighbors']=parts(scene,prior)
    updated=earlier.case_neighbors(scene)
    require(updated==case,('case contacts',[(k,n) for k,items in updated.items()
             for n in set(case[k])|set(items) if items.get(n)!=case[k].get(n)]))
    result['case_neighbors']=updated
    result['dials']=dial.compare(old,dial.observe(scene,bank))
    current=sightlines.from_scene(scene)
    require(current==base,'changed display clearance')
    result['sightlines']=dict(prior['sightlines'],before=base,after=current)
    result['centre']=audit.contact.centre_sweep(scene,15)
    result['throttle']=c08.sweep(scene)
    result['canopy']=clearances.canopy(scene,spec.NAMES+(spec.seat.station.POWER,))
    result['studio']=c08.controls(scene,trace,out.parent)
    normal=json.loads(json.dumps(result,sort_keys=True,allow_nan=False))
    for key in ('centre','throttle'):
        require(normal[key]==prior[key],('control regression',key))
    view_targets(prior['studio'],normal['studio'])
    require(digest(spec.SOURCE)==spec.V90 and digest(initial)==digest(assemble.MASTER)==assemble.V80
            and digest(trial)==trial_hash,'source change')
    with out.open('x',encoding='utf8') as stream:
        json.dump(normal,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print('PASS V91 saved footwells, right seat and hem, dial views and inherited V90 controls')


if __name__=='__main__':
    main()
