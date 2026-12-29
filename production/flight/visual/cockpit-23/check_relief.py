"""Reopen V89 after saving. Guard the inherited artwork against V88 and V80."""
from pathlib import Path
from unittest.mock import patch
import json
import sys
import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import build_relief as build
from build_relief import spec,require,scratch,digest
import check_detail as earlier
from check_detail import c08,audit,assemble,appearance_guard,clearances,sightlines
import support


def parts(scene,prior):
    controls,lower=spec.parts()
    kit=spec.changes(controls)
    spec88=spec.previous
    tiles=[row for row in spec.layout() if tuple(row[:2]) in controls.tiles()]
    layout=dict(size=2048,tiles=tiles,files=prior['maps']['C08'])
    with patch.object(spec88.prior.previous.station.forms,'controls',return_value=controls):
        checked=c08.check_asset(scene,layout)
    rows={}
    for key,shape in kit.items():
        name=key.removeprefix(spec.P)
        require([p.use_smooth for p in scene.objects[key].data.polygons]==shape.smooth,key+' normals')
        rows[key]=dict(checked[name],atlas='C08',motion='fixed')
    items={spec.P+k:obj for k,obj in controls.parts.items()}
    items.update(lower.parts)
    return rows,clearances.joined(scene,items),clearances.neighbors(scene,items)


def visibility(old,current):
    require(current==dict(old,framing=current['framing']),'display or control changed')
    a,b=(v['framing']['first_hits'] for v in (old,current))
    require(a.keys()==b.keys() and old['framing']['grid']==current['framing']['grid'],'coverage')
    for view,counts in a.items():
        require(counts.keys()==b[view].keys(),view)
        for obj,count in counts.items():
            hits=b[view][obj]
            if hits!=count:
                print('Visible samples',view,obj,count,hits,flush=True)
                require(spec.P+obj in spec.NAMES and hits>=count,('occlusion',view,obj,count,hits))


def main():
    trial,trace,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    initial=scratch(bpy.data.filepath)
    require(bpy.app.background and digest(initial)==assemble.V80 and trial.suffix=='.blend' and
            trial.stat().st_nlink==1 and out.parent.is_dir() and out.suffix=='.json' and
            not out.exists() and not out.is_symlink(),'isolated inputs and new report')
    prior=spec.source()
    require(digest(spec.SOURCE)==spec.V88 and digest(trace)==prior['studio']['input_sha256'],'inputs')
    parent=c08.open_copy(spec.SOURCE)
    inherited,old_graphs,before=audit.inventory(parent,spec.NAMES,())
    curves=earlier.curves(parent,True)
    base=sightlines.from_scene(parent)
    require(base==prior['sightlines']['after'],'V88 sightlines')
    previous_contacts=support.observed(parent)
    scene=c08.open_copy(trial)
    result=dict(aircraft_sha256=digest(trial),v88=spec.V88,blender=bpy.app.version_string,
                **{k:prior[k] for k in ('v87','v86','v85','v84','v83','v82','v81','v80','phase7','approval')})
    require(build.TITLE in bpy.data.texts,'missing notes')
    require(scene.get('C08 appearance')==spec.APPROVED==prior['approval'],'front panel approval')
    for rev,labels in enumerate((('C08',),('C09',),('C10','C11'),('C12','C13'),('C14','C15'),
                                ('C17','C18'),('C19','C20'),('C21','C22'),('C23','C24')),start=81):
        ancestor='phase7' if rev==81 else f'v{rev-1}'
        for code in labels:
            require(scene.get(code+' revision')==f'V{rev}'
                    and scene.get(code+' parent')==result[ancestor],code)
    frozen,graphs,after=audit.inventory(scene,spec.NAMES,())
    require(frozen==inherited,('inherited changes',[k for k in frozen if frozen[k]!=inherited[k]]))
    require(earlier.curves(scene,True)==curves=={k:prior['curves'][k] for k in curves},'curve data')
    require(len(c08.packed())==prior['packed_images']==inherited['images'],'packed images')
    require(support.observed(scene)==previous_contacts,'seat contacts')
    result.update(inherited=frozen,shaders=appearance_guard.verify(old_graphs,graphs),
                  triangles=dict(before=before,after=after),curves=prior['curves'],
                  packed_images=len(c08.packed()),maps=prior['maps'],controls_uv=spec.UV)
    result['parts'],result['joins'],result['neighbors']=parts(scene,prior)
    require(result['neighbors']==spec.previous.source()['neighbors'],'unexpected neighbours')
    current=sightlines.from_scene(scene)
    require(current==base,('rocker or shelf projection drift',current))
    result['sightlines']=dict(prior['sightlines'],before=base,after=current)
    result['centre']=audit.contact.centre_sweep(scene,15)
    result['throttle']=c08.sweep(scene)
    result['canopy']=clearances.canopy(scene,spec.NAMES+(spec.previous.prior.previous.station.POWER,))
    result['studio']=c08.controls(scene,trace,out.parent)
    normal=json.loads(json.dumps(result,sort_keys=True,allow_nan=False))
    visibility(prior['studio'],normal['studio'])
    for key in ('centre','throttle'):
        require(normal[key]==prior[key],('motion changed',key))
    require(digest(spec.SOURCE)==spec.V88 and digest(initial)==digest(assemble.MASTER)==assemble.V80
            and digest(trial)==result['aircraft_sha256'],'source change')
    with out.open('x',encoding='utf8') as dest:
        json.dump(normal,dest,indent=2,allow_nan=False)
        dest.write('\n')
    print('PASS V89',len(spec.NAMES),'fixed meshes, all inherited images and control sweeps')


if __name__=='__main__':
    main()
