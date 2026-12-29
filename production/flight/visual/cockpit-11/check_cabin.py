"""Reopen V83, check inherited artwork and assess visible joins on the saved meshes."""
import json
from hashlib import sha256
from pathlib import Path
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from assemble_cabin import C11,trim,require,digest,scratch
from rim_parts import Trim,SILLS,source,upper
from integrate import C09
import audit
from audit import c08,assemble,appearance_guard
import contacts

C10 = trim.C10
TILES09 = '6e6295045a1515bc73be2b9bc1c8389d33192532c09967e1bd3dbe0eaaf94e8c'
LOWER = {'pan','bolster:L','bolster:R'}


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def retained(layout):
    """Hash decoded pixels outside the three new swatches and their copied borders."""
    size = C09.size
    require(layout['size']==size and c08.md(layout['tiles'])==TILES09,'C09 layout')
    keep = np.ones((size,size),dtype=bool)
    for kind,tag,x,y,w,h in layout['tiles']:
        if tag in LOWER:
            keep[y-10:y+h+10,x-10:x+w+10] = False
    require(int(keep.sum())==layout['retained_pixels']==2878032,'C09 retained region')
    result = {}
    buffer = np.empty((size,size,4),dtype='f')
    for key in (C09.colour,C09.surface):
        image = bpy.data.images[key+'.png']
        require(image.packed_file and len(image.pixels)==buffer.size,key)
        image.pixels.foreach_get(buffer.reshape(-1))
        # Pixel arrays in Blender start at the bottom of the image.
        result[key] = sha256(buffer[::-1][keep].tobytes()).hexdigest()
    return result


def main():
    trial,seat,ledges,probe,out = map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and digest(scratch(bpy.data.filepath))==assemble.V80,'Use a V80 copy')
    require(trial.suffix=='.blend' and trial.stat().st_nlink==1 and
            not out.exists() and out.suffix=='.json' and out.parent.is_dir(),'Isolated paths')
    parent = read(upper.ROOT/'production/evidence/cockpit-09/manifest.json')
    require(digest(upper.SOURCE)==upper.V82==parent['aircraft_sha256'] and
            digest(probe)==parent['studio']['input_sha256'],'Check V82 and R3 probe')
    lower = read(scratch(seat/'lower/layout.json'))
    require(lower['original']==parent['maps'] and
            set(t for k,t in lower['modified'])==LOWER,'Lower revisions')
    result = dict(aircraft_sha256=digest(trial),v82=upper.V82,v81=parent['v81'],
                  v80=assemble.V80,phase7=parent['phase7'],approval=parent['approval'],
                  blender=bpy.app.version_string)
    original = c08.open_copy(upper.SOURCE)
    kit = Trim(source(original))
    back = upper.UpperSeat()
    tabs = upper.lap()
    changes = {**kit.parts,**back.parts,**tabs.parts}
    require(set(changes)==set((*upper.NAMES,*upper.LAP,*SILLS)),'Changed part list')
    keys = tuple(sorted(changes))
    prefixes = ('tj_c09_','tj_c10_','tj_c11_')
    same,shaders,base = audit.inventory(original,keys,prefixes)
    kept = retained(lower)
    print('BASE',len(keys),'V82 objects in scope',flush=True)
    scene = c08.open_copy(trial)
    for f in (C10,C11):
        require(scene.get(f.label+' parent')==upper.V82 and
                scene.get(f.label+' revision')=='V83' and f.title in bpy.data.texts,f.label)
    require(scene.get('C09 parent')==parent['v81'] and scene.get('C09 revision')=='V82' and
            scene.get('C08 revision')=='V81' and scene.get('C08 parent')==parent['phase7'],'Ancestry')
    after,current,counts = audit.inventory(scene,keys,prefixes)
    require(same==after,('Unexpected inherited change',[k for k in same if same[k]!=after[k]]))
    result['shaders'] = appearance_guard.verify(shaders,current)
    result['inherited'] = same
    result['triangles'] = dict(before=base,after=counts)
    require(kept==retained(lower),'C09 changed outside upholstery')
    result['lower'] = dict(retained_pixels_per_image=lower['retained_pixels'],changed=lower['modified'],
                           decoded_float_rgba_sha256=kept,original=parent['maps'])
    # The additions to the two lap ends reuse a subset of existing C09 swatches.
    used = [t for t in lower['tiles'] if tuple(t[:2]) in tabs.tiles()]
    result['parts'] = {}
    result['maps'] = {}
    for group,layout,finish in ((tabs,dict(lower,tiles=used),C09),
                                (back,read(scratch(seat/'layout.json')),C10),
                                (kit,read(scratch(ledges/'layout.json')),C11)):
        report = audit.check_parts(scene,group,layout,finish)
        for part in report.values():
            part.update(atlas=finish.label)
        result['parts'].update(report)
        result['maps'][finish.label] = layout['files']
    result['packed_images'] = len(c08.packed())
    require(result['packed_images']==same['images']+6,'Unexpected texture count')
    result['joins'] = contacts.joins(scene,changes)
    result['canopy'] = contacts.canopy(scene,changes)
    print('CONTACTS',sum(g['solid_count'] for g in result['joins'].values()),
          'shells,',result['canopy']['samples'],'canopy samples',flush=True)
    result['throttle'] = c08.sweep(scene)
    centre = result['centre'] = audit.contact.centre_sweep(scene,15)
    require(centre['contacts_per_part']==parent['centre']['contacts_per_part'] and
            centre['boot_interface']==parent['centre']['boot_interface'] and
            result['throttle']['intersections']==parent['throttle']['intersections'],'New control contact')
    result['studio'] = c08.controls(scene,probe,out.parent)
    require(digest(trial)==result['aircraft_sha256'] and digest(upper.SOURCE)==upper.V82 and
            digest(assemble.MASTER)==assemble.V80,'Changed source')
    with out.open('x',encoding='utf8') as file:
        json.dump(result,file,indent=2,sort_keys=True,allow_nan=False)
        file.write('\n')
    print('V83 VERIFIED',trial.name,len(keys),'objects,',result['studio']['cases'],'preview cases')


if __name__=='__main__':
    main()
