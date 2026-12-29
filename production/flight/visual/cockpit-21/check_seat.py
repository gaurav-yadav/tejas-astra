"""Compare a freshly opened V88 to V87, including every changed core and contact."""
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import sys

import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import build_seat as build
from build_seat import spec,require,scratch,digest
import support
import check_detail as past
from check_detail import c08,audit,assemble,appearance_guard,clearances,sightlines

station=spec.prior.previous.station


def protected(data):
    images={}
    buf=np.empty((2048,2048,4),dtype=np.float32)
    for family,keys in spec.FILES.items():
        outside=np.ones((2048,2048),dtype=bool)
        for _,tag,x,y,w,h in data['tiles'][family]:
            if tag in spec.TAGS[family]:
                require(outside[y:y+h,x:x+w].all(),tag+' overlap')
                outside[y:y+h,x:x+w]=False
        require(int(outside.sum())==data['sheets'][family]['outside'],family+' protected area')
        for key in keys:
            image=bpy.data.images[key+'.png']
            require(image.packed_file and len(image.pixels)==buf.size,key+' dimensions')
            image.pixels.foreach_get(buf.ravel())
            channels=np.broadcast_to(outside[:,:,None],buf.shape).copy()
            channels[:,:,3]=True
            if key=='tj_c08_rm':
                channels[:,:,(0,2)]=True
            if key=='tj_c09_surface':
                channels[:,:,2]=True
            images[key]=sha256(buf[::-1][channels].tobytes()).hexdigest()
    return images


def parts(scene,data,maps):
    controls=spec.prior.parts()[0]
    tables=spec.layout(data['tiles'])
    tiles=[row for row in tables['C08'] if tuple(row[:2]) in controls.tiles()]
    with patch.object(station.forms,'controls',return_value=controls):
        c08.check_asset(scene,dict(size=2048,tiles=tiles,files=maps['C08']))
    kit=station.geometry.Kit({})
    kit.parts=spec.shapes()
    used=[row for row in tables['C09'] if tuple(row[:2]) in kit.tiles()]
    checks=audit.check_parts(scene,kit,dict(tiles=used,size=2048,files=maps['C09']))
    current={key:dict(value,atlas='C09') for key,value in checks.items()}
    require(set(current)==set(spec.NAMES) and all(rec['motion']=='fixed' for rec in current.values()),
            'fixed geometry')
    return current,support.fixed(scene,kit.parts)


def main():
    trial,folder,trace,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    initial=scratch(bpy.data.filepath)
    require(bpy.app.background and digest(initial)==assemble.V80 and trial.suffix=='.blend' and
            trial.stat().st_nlink==1 and out.parent.is_dir() and out.suffix=='.json' and
            not out.exists() and not out.is_symlink(),'fresh report and isolated inputs')
    prior=spec.source()
    require(digest(spec.SOURCE)==spec.V87 and digest(trace)==prior['studio']['input_sha256'],'inputs')
    data=build.read(folder,prior)
    parent=c08.open_copy(spec.SOURCE)
    changes=spec.NAMES,tuple(key+'.png' for keys in spec.FILES.values() for key in keys)
    inherited,old_graphs,before=audit.inventory(parent,*changes)
    curves=past.curves(parent,True)
    pixels=protected(data)
    baseline=support.observed(parent)
    base=sightlines.from_scene(parent)
    require(base==prior['sightlines']['after'] and not baseline['additional'],'V87 data')
    scene=c08.open_copy(trial)
    result=dict(aircraft_sha256=digest(trial),v87=spec.V87,blender=bpy.app.version_string,
                **{k:prior[k] for k in ('v86','v85','v84','v83','v82','v81','v80','phase7','approval')})
    require(build.TITLE in bpy.data.texts,'missing build notes')
    for rev,labels in enumerate((('C08',),('C09',),('C10','C11'),('C12','C13'),
                                ('C14','C15'),('C17','C18'),('C19','C20'),('C21','C22')),start=81):
        ancestor='phase7' if rev==81 else f'v{rev-1}'
        for code in labels:
            require(scene.get(code+' revision')==f'V{rev}'
                    and scene.get(code+' parent')==result[ancestor],code)
    frozen,graphs,after=audit.inventory(scene,*changes)
    require(frozen==inherited,('inherited changes',[k for k in frozen if frozen[k]!=inherited[k]]))
    require(past.curves(scene,True)==curves=={k:prior['curves'][k] for k in curves},'curve data')
    require(len(c08.packed())==prior['packed_images']==inherited['images']+4,'packed set')
    require(protected(data)==pixels,'pixels outside the texture cores')
    maps={family:dict(sheet) for family,sheet in prior['maps'].items()}
    for family,entry in data['sheets'].items():
        maps[family].update(entry['files'])
    result.update(inherited=frozen,shaders=appearance_guard.verify(old_graphs,graphs),
                  triangles=dict(before=before,after=after),curves=prior['curves'],
                  packed_images=len(c08.packed()),maps=maps,
                  regions=dict(original=prior['maps'],protected=pixels,sheets=data['sheets']))
    result['parts'],result['joins']=parts(scene,data,maps)
    now=support.observed(scene)
    require(now['inherited']==baseline['inherited'],'original seat and boot contacts')
    require(set(now['additional'])=={'SM_TJ_Cushion','SM_TJ_In_ShoulderWeb_L','SM_TJ_In_LapEdge_L'},
            ('added contact',now['additional']))
    result['neighbors']=now
    links=support.lap_contacts(scene,spec.shapes()[spec.TAB])
    require(set(links['fold'])=={'bar','curl','SM_TJ_In_LapEdge_L'} and
            set(links['backing'])=={'bar','neck','disc','SM_TJ_In_ShoulderWeb_L','SM_TJ_Cushion'},
            ('lap contacts',links))
    result['lap_contacts']=links
    current=sightlines.from_scene(scene)
    require(current==base,('projection drift',current))
    result['sightlines']=dict(prior['sightlines'],before=base,after=current)
    result['centre']=audit.contact.centre_sweep(scene,15)
    result['throttle']=c08.sweep(scene)
    result['canopy']=clearances.canopy(scene,spec.NAMES+(station.POWER,))
    result['studio']=c08.controls(scene,trace,out.parent)
    normal=json.loads(json.dumps(result,sort_keys=True,allow_nan=False))
    for key in ('centre','throttle','studio'):
        require(normal[key]==prior[key],('motion or display change',key))
    require(digest(spec.SOURCE)==spec.V87 and digest(initial)==digest(assemble.MASTER)==assemble.V80
            and digest(trial)==result['aircraft_sha256'],'source change')
    with out.open('x',encoding='utf8') as dest:
        json.dump(normal,dest,indent=2,allow_nan=False)
        dest.write('\n')
    print('PASS V88',len(spec.NAMES),'fixed meshes, four pages and control sweeps')


if __name__=='__main__':
    main()
