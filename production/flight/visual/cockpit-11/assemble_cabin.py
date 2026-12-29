"""Combine the seat and rim directly on an isolated V82 input."""
from pathlib import Path
import json
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import rim_parts as rim
import trim
from integrate import Finish,shader,digest,fit,require,scratch,seat_adapter

C11 = Finish('C11','C11 • Inner ledges','UV_C11','V83 • Side trim',
             'tj_c11_trim','tj_c11_surface',640,())


def build(scene,folder):
    kit = rim.Trim(rim.source(scene))
    layout = json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    tiles = {(k,t):(x,y,w,h) for k,t,x,y,w,h in layout['tiles']}
    require(set(tiles)==kit.tiles() and len(tiles)==len(layout['tiles']),'Wrong ledge swatches')
    mat = shader(folder,layout,C11)
    for name,shape in kit.parts.items():
        fit(scene.objects[name],shape,mat,tiles,C11.size,C11)
    scene['C11 revision'] = 'V83'
    scene['C11 parent'] = rim.upper.V82
    bpy.data.texts.new(C11.title).write(
        'TEJAS MK1    /    C11    /    INNER TRIM\n\n'
        'The exposed faces below the fixed rubber are separate from the canopy.\n'
        'The stepped cheeks and joins are visual estimates. No new switches.\n'
        'C11 packs sRGB colour plus linear height, roughness and metallic data.\n')
    bpy.context.view_layer.update()
    seat_adapter.check(scene)


def main():
    src = scratch(bpy.data.filepath)
    seat,rails,out = map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and digest(src)==digest(rim.upper.SOURCE)==rim.upper.V82
            and src.stat().st_nlink==1,'Use an isolated V82 copy')
    require(not out.exists() and out.suffix=='.blend' and out.parent.is_dir(),'New scratch output required')
    scene = bpy.context.scene
    trim.build(scene,seat)
    build(scene,rails)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(out),copy=True,compress=True,
            relative_remap=False)=={'FINISHED'},'Save failed')
    require(digest(src)==rim.upper.V82,'Parent changed')
    print('C11 BUILT',out.name,out.stat().st_size,digest(out),flush=True)


if __name__=='__main__':
    main()
