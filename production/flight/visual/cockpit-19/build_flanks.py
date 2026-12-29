"""Add the four revised surfaces to an isolated V86. Always write a new file."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import bpy
import OpenImageIO as oiio

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import flanks as spec
from flanks import require, PIXELS
import assemble_detail as parent
from assemble_detail import revise,scratch,digest

TITLE='V87 • Lower sidewalls and display corners'


def read(folder):
    data=json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    maps=spec.prior()['maps']['C08']
    require(spec.layout(data['tiles'])==data['extended'],'unexpected atlas')
    require(data['original']==maps and data['files'].keys()==maps.keys() and
            data['files']['tj_c08_light']==maps['tj_c08_light'],'source page set')
    require(data['pixels']==314952 and data['outside']==2048*2048-314952,'painted area')
    require(data['rgb']==PIXELS and set(data['marks'])=={row[1] for row in spec.TILES},'paint')
    for key,stamp in PIXELS.items():
        path=scratch(folder/(key+'.png'))
        require(path.is_file() and digest(path)==data['files'][key]!=maps[key],key+' bytes')
        image=oiio.ImageInput.open(str(path))
        require(image is not None,key+' decoding')
        try:
            page=image.read_image(format=oiio.UINT8)
            require(page.shape[:2]==(2048,2048) and sha256(page.tobytes()).hexdigest()==stamp,
                    key+' pixels')
            for _,tag,x,y,w,h in spec.TILES:
                tile=page[y:y+h,x:x+w]
                require(sha256(tile.tobytes()).hexdigest()==data['marks'][tag][key],tag+' core')
        finally:
            image.close()
    return data


def install(scene,folder,data):
    selected={k:data['original'][k] for k in spec.FILES}
    parent.update_images(folder,{'C08':dict(original=selected,files=data['files'])})
    controls=spec.parts()[0]
    tiles={tuple(r[:2]):tuple(r[2:]) for r in data['extended']}
    for name,shape in spec.changes(controls).items():
        obj=scene.objects[name]
        old=obj.data.name
        require(obj.active_material.name==revise.build.MATERIAL,name+' material')
        revise.build.install(obj,shape,obj.active_material,tiles,2048)
        obj.data.polygons.foreach_set('use_smooth',shape.smooth)
        obj.data.update()
        obj.data.name=old
    for tag in ('C19','C20'):
        scene[tag+' revision']='V87'
        scene[tag+' parent']=spec.V86
    bpy.data.texts.new(TITLE).write(
        'TEJAS Mk1    /    V87    /    Cockpit studies\n\n'
        'Complete V86 with folded lower rail liners and short steps at the display corners.\n'
        'The pale detail beside the left display is a fixed visual interpretation.\n'
        'Inspect idle and full positions of the existing throttle. Compare both side consoles.\n'
        'All swatches use previously empty space in the C08 atlas. No new light or control.\n'
        'See production/evidence/cockpit-19/README.md for evidence and limits.\n')
    bpy.context.view_layer.update()
    revise.seat_adapter.check(scene)


def main():
    src=scratch(bpy.data.filepath)
    folder,dest=map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and src.is_file() and src.stat().st_nlink==1 and
            digest(src)==digest(spec.SOURCE)==spec.V86 and src!=spec.SOURCE,'isolated V86')
    require(dest.suffix=='.blend' and dest.parent.is_dir() and
            not dest.exists() and not dest.is_symlink(),'fresh output')
    scene=bpy.context.scene
    require(scene.get('C18 revision')=='V86' and TITLE not in bpy.data.texts,'source labels')
    install(scene,folder,read(folder))
    require(bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=False,
            compress=True)=={'FINISHED'},'save')
    require(digest(src)==digest(spec.SOURCE)==spec.V86,'V86 changed')
    print('V87',dest.name,dest.stat().st_size,digest(dest),flush=True)


if __name__=='__main__':
    main()
