"""Check V87 against V86 after a fresh open. Include the fixed sides in the motion sweep."""
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import sys

import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import build_flanks as build
from build_flanks import spec,require,scratch,digest
import check_detail as previous
from check_detail import c08,audit,assemble,appearance_guard,clearances,sightlines


def protected(data):
    outside=np.ones((2048,2048),dtype=bool)
    pad=spec.PAD
    for _,tag,x,y,w,h in spec.TILES:
        region=np.s_[y-pad:y+h+pad,x-pad:x+w+pad]
        require(outside[region].all(),tag+' gutter')
        outside[region]=False
    require(int(outside.sum())==data['outside'],'protected atlas')
    images={}
    buf=np.empty((2048,2048,4),dtype=np.float32)
    for key in spec.FILES:
        image=bpy.data.images[key+'.png']
        require(image.packed_file and len(image.pixels)==buf.size,key+' dimensions')
        image.pixels.foreach_get(buf.ravel())
        images[key]=sha256(buf[::-1][outside].tobytes()).hexdigest()
    return images


def parts(scene,data):
    controls,lower,_,_=spec.parts()
    kit=spec.changes(controls)
    tiles=[row for row in data['extended'] if tuple(row[:2]) in controls.tiles()]
    with patch.object(spec.previous.station.forms,'controls',return_value=controls):
        check=c08.check_asset(scene,dict(size=2048,tiles=tiles,files=data['files']))
    rows={}
    for key,shape in kit.items():
        name=key.removeprefix(spec.P)
        require([f.use_smooth for f in scene.objects[key].data.polygons]==shape.smooth,key+' shading')
        rows[key]=dict(check[name],atlas='C08',motion='fixed')
    items={spec.P+k:obj for k,obj in controls.parts.items()}
    items.update(lower.parts)
    return rows,kit,clearances.joined(scene,items),clearances.neighbors(scene,items)


def visibility(before,after):
    require(after==dict(before,framing=after['framing']),'changed controls or displays')
    a,b=(d['framing']['first_hits'] for d in (before,after))
    require(a.keys()==b.keys() and before['framing']['grid']==after['framing']['grid'],'camera set')
    for view,old in a.items():
        require(old.keys()==b[view].keys(),view)
        for name,count in old.items():
            hits=b[view][name]
            if hits==count:
                continue
            print('Visible grid samples',view,name,count,hits,flush=True)
            require(spec.P+name in spec.NAMES and hits>=count,('occlusion',view,name,count,hits))


def main():
    trial,folder,trace,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    initial=scratch(bpy.data.filepath)
    require(bpy.app.background and digest(initial)==assemble.V80 and trial.suffix=='.blend' and
            trial.stat().st_nlink==1 and out.parent.is_dir() and out.suffix=='.json' and
            not out.exists() and not out.is_symlink(),'fresh report and isolated inputs')
    prior=spec.prior()
    require(digest(spec.SOURCE)==spec.V86 and digest(trace)==prior['studio']['input_sha256'],'inputs')
    data=build.read(folder)
    parent=c08.open_copy(spec.SOURCE)
    changes=spec.NAMES,tuple(key+'.png' for key in spec.FILES)
    inherited,old_graphs,before=audit.inventory(parent,*changes)
    curves=previous.curves(parent,True)
    pixels=protected(data)
    base=sightlines.from_scene(parent)
    require(base==prior['sightlines']['after'],'V86 sightline data')
    scene=c08.open_copy(trial)
    result=dict(aircraft_sha256=digest(trial),v86=spec.V86,blender=bpy.app.version_string,
                **{k:prior[k] for k in ('v85','v84','v83','v82','v81','v80','phase7','approval')})
    require(build.TITLE in bpy.data.texts,'missing build notes')
    for rev,labels in enumerate((('C08',),('C09',),('C10','C11'),('C12','C13'),
                                ('C14','C15'),('C17','C18'),('C19','C20')),start=81):
        ancestor='phase7' if rev==81 else f'v{rev-1}'
        for code in labels:
            require(scene.get(code+' revision')==f'V{rev}'
                    and scene.get(code+' parent')==result[ancestor],code)
    frozen,graphs,after=audit.inventory(scene,*changes)
    require(frozen==inherited,('changed inherited data',[k for k in frozen if frozen[k]!=inherited[k]]))
    require(previous.curves(scene,True)==curves=={k:prior['curves'][k] for k in curves},'curve data')
    require(len(c08.packed())==prior['packed_images']==inherited['images']+3,'packed set')
    require(protected(data)==pixels,'pixels outside the new swatches')
    result.update(inherited=frozen,shaders=appearance_guard.verify(old_graphs,graphs),
                  triangles=dict(before=before,after=after),curves=prior['curves'],
                  packed_images=len(c08.packed()),maps=dict(prior['maps'],C08=data['files']),
                  regions=dict(original=prior['maps'],protected=pixels,marks=data['marks'],
                               pixels=data['pixels'],tiles=spec.TILES,rgb=data['rgb']))
    result['parts'],active,result['joins'],result['neighbors']=parts(scene,data)
    require(result['neighbors']==prior['neighbors'],'contact list')
    current=sightlines.from_scene(scene)
    require(current==base,('projection drift',current))
    result['sightlines']=dict(prior['sightlines'],before=base,after=current)
    result['centre']=audit.contact.centre_sweep(scene,15)
    result['throttle']=c08.sweep(scene)
    result['canopy']=clearances.canopy(scene,tuple(active)+(spec.previous.station.POWER,))
    result['studio']=c08.controls(scene,trace,out.parent)
    normal=json.loads(json.dumps(result,sort_keys=True,allow_nan=False))
    visibility(prior['studio'],normal['studio'])
    for key in ('centre','throttle'):
        require(normal[key]==prior[key],('motion',key))
    require(digest(spec.SOURCE)==spec.V86 and digest(initial)==digest(assemble.MASTER)==assemble.V80
            and digest(trial)==result['aircraft_sha256'],'source change')
    with out.open('x',encoding='utf8') as dest:
        json.dump(normal,dest,indent=2,allow_nan=False)
        dest.write('\n')
    print('PASS V87',len(active),'fixed meshes, both rails and grip positions')


if __name__=='__main__':
    main()
