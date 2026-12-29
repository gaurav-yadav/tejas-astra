"""Fit the upper cushion and shoulder trim on an isolated copy of V82."""
import json
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import upper
from integrate import Finish, fit, shader, digest, require, scratch, seat_adapter

C10 = Finish('C10','C10 • Upper seat','UV_C10','V83 • Upper seat',
             'tj_c10_back','tj_c10_surface',1024,())


def lower_cover(folder):
    from integrate import C09
    required = json.loads((upper.ROOT/'production/evidence/cockpit-09/manifest.json').read_text())['maps']
    data = json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    require(data['original']==required and set(data['files'])==set(required),'Wrong lower atlas')
    for key,old_hash in required.items():
        path = scratch(folder/(key+'.png'))
        old = bpy.data.images[path.name]
        require(old.users==1 and len(old.packed_files)==1 and digest(path)==data['files'][key],path.name)
        from hashlib import sha256
        require(sha256(old.packed_file.data).hexdigest()==old_hash,'Wrong old '+key)
        image = bpy.data.images.load(str(path),check_existing=False)
        require(tuple(image.size)==(C09.size,C09.size),'Wrong new atlas size')
        image.colorspace_settings.name = old.colorspace_settings.name
        image.filepath_raw = old.filepath
        raw = path.read_bytes()
        image.pack(data=raw,data_len=len(raw))
        old.user_remap(image)
        require(old.users==0 and image.users==1,'Image use changed')
        bpy.data.images.remove(old)
        image.name = path.name
    # Preserve the two C09 fixtures and the material identity. Reuse their
    # unchanged swatches for the short folded tips on the same objects.
    tiles = {(k,t):(x,y,w,h) for k,t,x,y,w,h in data['tiles']}
    material = bpy.data.materials[C09.name]
    for key,shape in upper.lap().parts.items():
        obj = bpy.context.scene.objects[key]
        mesh_name = obj.data.name
        require(obj.active_material==material,'Unexpected lap material')
        fit(obj,shape,material,tiles,C09.size,C09)
        obj.data.name = mesh_name


def build(scene,folder):
    require(scene.get('C09 revision')=='V82' and scene.frame_current==1
            and not bpy.data.libraries and len(scene.objects)==775,'Expected a complete V82')
    seat_adapter.check(scene)
    kit = upper.UpperSeat()
    layout = json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    tiles = {(k,t):(x,y,w,h) for k,t,x,y,w,h in layout['tiles']}
    require(set(tiles)==kit.tiles() and len(tiles)==len(layout['tiles']),'Wrong C10 atlas layout')
    lower_cover(folder/'lower')
    material = shader(folder,layout,C10)
    for name,shape in kit.parts.items():
        fit(scene.objects[name],shape,material,tiles,C10.size,C10)
    scene['C10 parent'] = upper.V82
    scene['C10 revision'] = 'V83'
    bpy.data.texts.new(C10.title).write(
        'TEJAS MK1    /    UPPER SEAT    /    C10\n\n'
        'The vacant backrest, head pad, rail covers and folded belts are illustrative.\n'
        'The five moving grip parts and separate throttle are inherited from V82.\n'
        'The side warning plates and C09 web attachment positions are preserved.\n'
        'The lower seat uses three revised textile swatches in the two C09 images.\n'
        'The short cloth folds end at the two C09 fittings. Their shape is an estimate.\n'
        'C10 packs sRGB colour plus linear relief, roughness and metal channels.\n'
        'This is artwork. The earlier Windows package remains separate.\n')
    bpy.context.view_layer.update()
    seat_adapter.check(scene)


def run():
    src = scratch(bpy.data.filepath)
    folder,out = map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and digest(src)==upper.V82 and src.stat().st_nlink==1,
            'Use an independent V82 copy in background Blender')
    require(not out.exists() and out.suffix=='.blend' and out.parent.is_dir(),'Fresh scratch path required')
    build(bpy.context.scene,folder)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(out),copy=True,compress=True,
        relative_remap=False)=={'FINISHED'},'Save failed')
    require(digest(src)==upper.V82,'Changed parent')
    print('C10 BUILT',out.name,out.stat().st_size,digest(out),flush=True)


if __name__=='__main__':
    run()
