"""Audit an isolated, saved V85 against V84, including both changed sheets."""
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import sys
import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import make_station as make
from make_station import station,forms,digest,require,scratch
from station import controls
import clearances
import sightlines
import audit
from audit import assemble,c08,appearance_guard

KEPT={'C08':3182592,'C09':2957312}


def checksum(array):
    return sha256(array.tobytes()).hexdigest()


def retained(data):
    """Read actual Blender images. Test the unchanged areas and reserved channels."""
    n=2048
    buf=np.empty((n,n,4),dtype='f')
    known={}
    for group,layout in data.items():
        keep=np.ones((n,n),bool)
        old=keep.copy()
        margin=layout['pad'] if group=='C08' else 0
        found=[]
        for kind,tag,x,y,w,h in layout['tiles']:
            if tag in make.AREAS[group]:
                zone=np.s_[y-margin:y+h+margin,x-margin:x+w+margin]
                require(keep[zone].all(),('Duplicate patch',tag))
                keep[zone]=False
                found.append(tag)
                if tag in layout['added']:
                    old[zone]=False
        require(sorted(found)==sorted(make.AREAS[group]) and
                keep.sum()==KEPT[group]==layout['retained_pixels'],group+' coverage')
        for key in layout['original']:
            image=bpy.data.images[key+'.png']
            require(len(image.pixels)==buf.size and image.packed_file,key)
            image.pixels.foreach_get(buf.ravel())
            pixels=buf[::-1]
            known[key]=checksum(pixels[keep])
            if key=='tj_c08_rm':
                known['constant_and_metal']=checksum(pixels[old][:,(0,2)])
            if key=='tj_c09_surface':
                known['seat_metal']=checksum(pixels[:,:,2])
    return known


def checked_meshes(scene,maps):
    control,lower=station.build()
    table=maps['C08']
    active=control.tiles()
    used=[row for row in table['tiles'] if tuple(row[:2]) in active]
    with patch.object(forms,'controls',return_value=control):
        records=c08.check_asset(scene,dict(table,tiles=used))
    report={}
    for key,shape in control.parts.items():
        name=forms.PREFIX+key
        require([p.use_smooth for p in scene.objects[name].data.polygons]==shape.smooth,name)
        report[name]=dict(records[key],atlas='C08',
                          motion='power grip' if name==station.POWER else 'fixed')
    table=maps['C09']
    used=[row for row in table['tiles'] if tuple(row[:2]) in lower.tiles()]
    for key,record in audit.check_parts(scene,lower,dict(table,tiles=used)).items():
        report[key]=dict(record,atlas='C09')
    require(report.keys()==set(station.NAMES),'Unexpected changed objects')
    return report,controls.parts(control,lower)


def main():
    trial,folder,probe,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and digest(scratch(bpy.data.filepath))==assemble.V80,
            'Launch the inherited checks with a V80 copy')
    require(trial.suffix=='.blend' and trial.stat().st_nlink==1 and out.suffix=='.json' and
            out.parent.is_dir() and not out.exists(),'Use a fresh receipt and separate inputs')
    parent=make.parent_record()
    data=make.layouts(folder,parent)
    require(digest(probe)==parent['studio']['input_sha256'],'Check the input trace')
    result=dict(aircraft_sha256=digest(trial),v84=station.V84,blender=bpy.app.version_string,
                **{k:parent[k] for k in ('v83','v82','v81','v80','phase7','approval')})
    prefixes=('tj_c08_','tj_c09_')
    original=c08.open_copy(station.SOURCE)
    same,graphs,before=audit.inventory(original,station.NAMES,prefixes)
    kept=retained(data)
    old_fit=sightlines.from_scene(original)
    scene=c08.open_copy(trial)
    for label,rev,prior in (('C08','V81','phase7'),('C09','V82','v81'),
                            ('C10','V83','v82'),('C11','V83','v82'),
                            ('C12','V84','v83'),('C13','V84','v83'),
                            ('C14','V85','v84'),('C15','V85','v84')):
        require(scene.get(label+' revision')==rev and scene.get(label+' parent')==result[prior],label)
    require(make.TITLE in bpy.data.texts,'Missing artwork note')
    inherited,current,after=audit.inventory(scene,station.NAMES,prefixes)
    require(same==inherited,('Changed outside scope',[k for k in same if same[k]!=inherited[k]]))
    result.update(inherited=inherited,shaders=appearance_guard.verify(graphs,current),
                  triangles=dict(before=before,after=after),packed_images=len(c08.packed()))
    require(result['packed_images']==parent['packed_images']==same['images']+6,'Image count')
    require(kept==retained(data),'Unrelated pixels or protected channels changed')
    result['regions']=dict(retained_pixels_per_map=KEPT,changed=make.AREAS,
                           protected_rgba_sha256=kept,original=parent['maps'])
    result['maps']={**parent['maps'],**{k:v['files'] for k,v in data.items()}}
    result['parts'],shapes=checked_meshes(scene,data)
    print('SURFACES',len(shapes),'objects',flush=True)
    result['joins']=clearances.joined(scene,shapes)
    result['neighbors']=clearances.neighbors(scene,shapes)
    new_fit=sightlines.from_scene(scene)
    require(all(v['gap_px']>0 for side in new_fit['rockers'].values() for v in side.values()),
            ('Display rocker overlap',new_fit))
    result['sightlines']=dict(before=old_fit['rockers'],after=new_fit['rockers'],
            shelf=dict(before=old_fit['shelf'],after=new_fit['shelf']),frame=1,
            size=[3440,1440],source=digest(sightlines.SOURCE))
    print('FITTINGS',sum(g['solid_count'] for g in result['joins'].values()),flush=True)
    centre=result['centre']=audit.contact.centre_sweep(scene,15)
    throttle=result['throttle']=c08.sweep(scene)
    require(centre['contacts_per_part']==parent['centre']['contacts_per_part'] and
            centre['boot_interface']==parent['centre']['boot_interface'] and
            throttle['intersections']==parent['throttle']['intersections'],'New grip contact')
    result['canopy']=clearances.canopy(scene,shapes)
    result['studio']=c08.controls(scene,probe,out.parent)
    require(digest(trial)==result['aircraft_sha256'] and digest(station.SOURCE)==station.V84 and
            digest(assemble.MASTER)==assemble.V80,'Changed input')
    with out.open('x',encoding='utf-8') as f:
        json.dump(result,f,sort_keys=True,allow_nan=False,indent=2)
        f.write('\n')
    print('V85 VERIFIED',trial.name,len(shapes),'meshes',result['studio']['cases'],'replay cases')


if __name__=='__main__':
    main()
