"""Fit the C12 / C13 visual changes to a disposable V83 copy."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import controls
from controls import forms
import build
import integrate
from integrate import C09, digest, require, scratch, seat_adapter

TILES08 = 'abbd747a4a6077c21c049a470419ffcfded914c72d4197cbd69d47d8d71215a8'
TILES09 = '6e6295045a1515bc73be2b9bc1c8389d33192532c09967e1bd3dbe0eaaf94e8c'
TITLE = 'V84 • Grip, footwells and consoles'


def tiles(rows, expected):
    require(sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()==expected,
            'Unexpected atlas layout')
    return {(key,tag):(x,y,w,h) for key,tag,x,y,w,h in rows}


def maps(folder):
    data = json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    source = controls.ROOT/'production/evidence/cockpit-08/manifest.json'
    expected = json.loads(source.read_text(encoding='utf8'))['maps']
    lamp = 'tj_c08_light'
    require(data['original']==expected and data['files'].keys()==expected.keys() and
            data['files'][lamp]==expected[lamp] and data['size']==2048 and data['pad']==9,
            'Check C08 source and lamp map')
    return data


def pack(folder,data):
    for key,original in data['original'].items():
        path = scratch(folder/(key+'.png'))
        old = bpy.data.images[path.name]
        raw = path.read_bytes()
        require(old.users==1 and len(old.packed_files)==1 and
                sha256(raw).hexdigest()==data['files'][key] and
                sha256(old.packed_file.data).hexdigest()==original, path)
        if data['files'][key]==original:
            continue
        image = bpy.data.images.load(str(path),check_existing=False)
        require(tuple(image.size)==(2048,2048),key)
        image.colorspace_settings.name = old.colorspace_settings.name
        image.filepath_raw = old.filepath
        image.pack(data=raw,data_len=len(raw))
        old.user_remap(image)
        require(old.users==0 and image.users==1,'Image use changed')
        bpy.data.images.remove(old)
        image.name = path.name


def main():
    source = scratch(bpy.data.filepath)
    folder,out = map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and source.stat().st_nlink==1 and
            digest(source)==digest(controls.SOURCE)==controls.V83,'Isolated V83 input only')
    require(not out.exists() and out.suffix=='.blend' and out.parent.is_dir(),'Use a new .blend path')
    scene = bpy.context.scene
    require(scene.get('C11 revision')=='V83' and TITLE not in bpy.data.texts,'Unexpected parent')
    data = maps(folder)
    control,seat = controls.revise()
    layout = tiles(data['tiles'],TILES08)
    lower = tiles(data['lower'],TILES09)
    require(control.tiles()<=layout.keys() and seat.tiles()<=lower.keys(),'Missing swatches')
    pack(folder,data)
    for key,shape in control.parts.items():
        obj = scene.objects[forms.PREFIX+key]
        name = obj.data.name
        require(obj.active_material.name==build.MATERIAL,key)
        build.install(obj,shape,obj.active_material,layout,data['size'])
        # Blender's angle split resets polygon smoothing. Preserve flat panels
        # and turned edges exactly as on the C09 seat and grip.
        obj.data.polygons.foreach_set('use_smooth',shape.smooth)
        obj.data.update()
        obj.data.name = name
    for key,shape in seat.parts.items():
        obj = scene.objects[key]
        name = obj.data.name
        require(obj.active_material.name==C09.name,key)
        integrate.fit(obj,shape,obj.active_material,lower,C09.size)
        obj.data.name = name
    for tag in ('C12','C13'):
        scene[tag+' revision'] = 'V84'
        scene[tag+' parent'] = controls.V83
    bpy.data.texts.new(TITLE).write(
        'TEJAS MK1    /    V84    /    PILOT STATION\n\n'
        'Based on the full V83 aircraft. Retains its panel, exterior and motion.\n'
        'The revised lower seat and grip cap keep the C09 material.\n'
        'The fixed footwells and side panels reuse C08 with updated swatches.\n'
        'The heights, spacing, lens marks and finish are visual estimates.\n'
        'The toe faces and console are static. No new simulator bindings.\n'
        'See production/evidence/cockpit-12/README.md for the comparison.\n')
    bpy.context.view_layer.update()
    seat_adapter.check(scene)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(out),copy=True,compress=True,
        relative_remap=False)=={'FINISHED'},'Save failed')
    require(digest(source)==controls.V83,'Source changed')
    print('V84 saved',out.name,out.stat().st_size,digest(out))


if __name__=='__main__':
    main()
