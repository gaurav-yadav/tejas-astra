"""Audit a reopened C12 / C13 result against the full V83 source."""
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import revise
from revise import C09,controls,forms,digest,require,scratch
import bonds
import audit
from audit import assemble,c08,appearance_guard

C08 = 'tj_c08_'
REGIONS = {'group:INTEGRAL','group:LOCAL','group:DISPLAY','group:LIGHT',
           'toe:L','toe:R','heel:L','heel:R'}
EXTRA = {'filters','posts'}


def retained(layout):
    """The preserved rectangle set is determined independently of the list of changes."""
    n,pad = layout['size'],layout['pad']
    keep = np.ones((n,n),dtype=bool)
    extra = np.zeros_like(keep)
    changed,added = [],[]
    for key,tag,x,y,w,h in layout['tiles']:
        block = np.s_[y-pad:y+h+pad,x-pad:x+w+pad]
        if tag in REGIONS:
            keep[block] = False
            changed.append([key,tag])
        if tag in EXTRA:
            keep[block] = False
            extra[block] = True
            added.append([key,tag,x,y,w,h])
    require(len(changed)==len(REGIONS) and changed==layout['modified'] and
            len(added)==len(EXTRA) and added==layout['added'],'Incorrect swatch inventory')
    require(keep.sum()==layout['retained_pixels']==3230560,'Unexpected protected region')
    buf = np.empty((n,n,4),dtype='f')
    def checksum(arr):
        return sha256(arr.tobytes()).hexdigest()
    known = {}
    for k in layout['original']:
        image = bpy.data.images[k+'.png']
        require(len(image.pixels)==buf.size and image.packed_file,k)
        image.pixels.foreach_get(buf.ravel())
        known[k] = checksum(buf[::-1][keep])
        if k==C08+'rm':
            known['constant_metal'] = checksum(buf[::-1][~extra][:,(0,2)])
    return known


def checked_meshes(scene,data,parent):
    control,seat = controls.revise()
    combined = forms.controls()
    combined.parts.update(control.parts)
    # Check all eleven C08 objects using the original verifier. A few swatches
    # from the old right panel are deliberately retained for earlier variants.
    used = combined.tiles()
    current = [t for t in data['tiles'] if tuple(t[:2]) in used]
    with patch.object(forms,'controls',return_value=combined):
        stations = c08.check_asset(scene,dict(data,tiles=current))
    report = {}
    for key,shape in control.parts.items():
        name = forms.PREFIX+key
        obj = scene.objects[name]
        require([poly.use_smooth for poly in obj.data.polygons]==shape.smooth,name)
        report[name] = dict(stations[key],atlas='C08',motion='fixed')
    lower = dict(size=C09.size,files=parent['maps']['C09'],
                 tiles=[t for t in data['lower'] if tuple(t[:2]) in seat.tiles()])
    for key,record in audit.check_parts(scene,seat,lower).items():
        report[key] = dict(record,atlas='C09')
    require(report.keys()==set(controls.NAMES),'Expected ten changed meshes')
    return report,controls.parts(control,seat)


def main():
    trial,folder,probe,out = map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and digest(scratch(bpy.data.filepath))==assemble.V80,
            'Launch the inherited checks with a V80 copy')
    require(trial.suffix=='.blend' and trial.stat().st_nlink==1 and out.suffix=='.json' and
            out.parent.is_dir() and not out.exists(),'Use a new receipt and separate inputs')
    parent = json.loads((controls.ROOT/'production/evidence/cockpit-10/manifest.json').read_text())
    data = revise.maps(folder)
    revise.tiles(data['tiles'],revise.TILES08)
    revise.tiles(data['lower'],revise.TILES09)
    require(digest(controls.SOURCE)==parent['aircraft_sha256']==controls.V83 and
            digest(probe)==parent['studio']['input_sha256'],'Check the parent and replay')
    result = dict(aircraft_sha256=digest(trial),v83=controls.V83,blender=bpy.app.version_string,
                  **{k:parent[k] for k in ('v82','v81','v80','phase7','approval')})
    original = c08.open_copy(controls.SOURCE)
    same,graphs,before = audit.inventory(original,controls.NAMES,(C08,))
    kept = retained(data)
    scene = c08.open_copy(trial)
    for label,revision,prior in (('C08','V81',parent['phase7']),('C09','V82',parent['v81']),
                                 ('C10','V83',parent['v82']),('C11','V83',parent['v82']),
                                 ('C12','V84',controls.V83),('C13','V84',controls.V83)):
        require(scene.get(label+' revision')==revision and scene.get(label+' parent')==prior,label)
    require(revise.TITLE in bpy.data.texts, 'Missing artwork note')
    inherited,current,after = audit.inventory(scene,controls.NAMES,(C08,))
    require(same==inherited,('Changed outside scope',[k for k in same if same[k]!=inherited[k]]))
    result.update(inherited=inherited,shaders=appearance_guard.verify(graphs,current),
                  triangles=dict(before=before,after=after),packed_images=len(c08.packed()))
    require(result['packed_images']==parent['packed_images']==same['images']+4,'Image count')
    require(kept==retained(data),'Unrelated pixels or constant / metal channels changed')
    result['regions'] = dict(retained_pixels_per_map=data['retained_pixels'],
                             modified=data['modified'],added=data['added'],
                             decoded_float_rgba_sha256=kept,original=data['original'])
    result['maps'] = dict(C08=data['files'],**parent['maps'])
    result['parts'],shapes = checked_meshes(scene,data,parent)
    result['joins'] = bonds.attached(scene,shapes)
    print('SURFACES',len(shapes),'objects,',
          sum(g['solid_count'] for g in result['joins'].values()),'pieces',flush=True)
    centre = result['centre'] = audit.contact.centre_sweep(scene,15)
    throttle = result['throttle'] = c08.sweep(scene)
    require(centre['contacts_per_part']==parent['centre']['contacts_per_part'] and
            centre['boot_interface']==parent['centre']['boot_interface'] and
            throttle['intersections']==parent['throttle']['intersections'],'New grip contact')
    result['canopy'] = bonds.contacts.canopy(scene,shapes)
    result['studio'] = c08.controls(scene,probe,out.parent)
    require(digest(trial)==result['aircraft_sha256'] and digest(controls.SOURCE)==controls.V83 and
            digest(assemble.MASTER)==assemble.V80,'Changed input')
    with out.open('x',encoding='utf8') as f:
        json.dump(result,f,sort_keys=True,allow_nan=False,indent=2)
        f.write('\n')
    print('V84 VERIFIED',trial.name,len(shapes),'meshes',result['studio']['cases'],'replay cases')


if __name__=='__main__':
    main()
