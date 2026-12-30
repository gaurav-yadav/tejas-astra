"""Add the two revised groups to an isolated V91. Always write a new file."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import bpy
import OpenImageIO as oiio

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import deck_fit as spec
from deck_fit import require, PIXELS
import assemble_detail as parent
from assemble_detail import revise,scratch,digest

TITLE='V92 • Left fitting and right toggles'


def read(folder):
    data=json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    maps=spec.source()['maps']['C08']
    require(spec.layout()==data['extended'] and data['tiles']==spec.layout()[:-1],'unexpected atlas')
    require(data['original']==maps and data['files'].keys()==maps.keys() and
            data['files']['tj_c08_light']==maps['tj_c08_light'],'source page set')
    require(data['pixels']==20736 and data['outside']==2048*2048-20736,'painted area')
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
    for name in spec.NAMES:
        shape=controls.parts[name.removeprefix(spec.P)]
        obj=scene.objects[name]
        old=obj.data.name
        require(obj.active_material.name==revise.build.MATERIAL,name+' material')
        revise.build.install(obj,shape,obj.active_material,tiles,2048)
        obj.data.polygons.foreach_set('use_smooth',shape.smooth)
        obj.data.update()
        obj.data.name=old
    for tag in ('C29','C30'):
        scene[tag+' revision']='V92'
        scene[tag+' parent']=spec.V91
    bpy.data.texts.new(TITLE).write(
        'TEJAS Mk1    /    V92    /    Cockpit studies\n\n'
        'V91 with a shorter projection over the left deck and quieter inserts on the right.\n'
        'The pale detail beside the left display is a fixed visual interpretation.\n'
        'Inspect idle and full positions of the existing throttle. Compare both side consoles.\n'
        'The right caps use an empty patch of the C08 atlas. No new light or control.\n'
        'See production/evidence/cockpit-29/README.md for evidence and limits.\n')
    bpy.context.view_layer.update()
    revise.seat_adapter.check(scene)


def main():
    src=scratch(bpy.data.filepath)
    folder,dest=map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and '--disable-autoexec' in sys.argv and src.is_file() and src.stat().st_nlink==1 and
            digest(src)==digest(spec.SOURCE)==spec.V91 and src!=spec.SOURCE,'isolated V91')
    require(dest.suffix=='.blend' and dest.parent.is_dir() and
            not dest.exists() and not dest.is_symlink(),'fresh output')
    scene=bpy.context.scene
    require(scene.get('C28 revision')=='V91' and TITLE not in bpy.data.texts,'source labels')
    install(scene,folder,read(folder))
    require(bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=False,
            compress=True)=={'FINISHED'},'save')
    require(digest(src)==digest(spec.SOURCE)==spec.V91,'V91 changed')
    print('V92',dest.name,dest.stat().st_size,digest(dest),flush=True)


if __name__=='__main__':
    main()
