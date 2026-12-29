"""Install revised C09 lap and gaiter details and selected finishes on an isolated V87."""
from hashlib import sha256
from pathlib import Path
import json
import sys

import bpy
import OpenImageIO as oiio

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import vacant as spec
from vacant import require
import assemble_detail as parent
from assemble_detail import digest,revise,scratch

TITLE='V88 • Seat, gaiter and footwells'
PIXELS=spec.PIXELS


def read(folder,source):
    data=json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    spec.layout(data['tiles'])
    sheets=data['sheets']
    require(sheets.keys()==spec.FILES.keys(),'finish groups')
    for family,keys in spec.FILES.items():
        entry=sheets[family]
        require(entry['original']=={k:source['maps'][family][k] for k in keys}
                and entry['files'].keys()==entry['original'].keys() and
                set(entry['changed_channels'])==set(spec.TAGS[family]),family+' coverage')
        for key in keys:
            p=scratch(folder/(key+'.png'))
            require(p.is_file() and digest(p)==entry['files'][key]!=entry['original'][key],
                    key+' page')
            reader=oiio.ImageInput.open(str(p))
            require(reader is not None,key+' decoding')
            try:
                page=reader.read_image(format=oiio.UINT8)
                require(page.shape==(2048,2048,3) and
                        sha256(page.tobytes()).hexdigest()==entry['pixels'][key]==PIXELS[key],
                        key+' RGB')
            finally:
                reader.close()
    return data


def install(scene,data,folder):
    parent.update_images(folder,data['sheets'])
    tiles={tuple(r[:2]):tuple(r[2:]) for r in data['tiles']['C09']}
    for key,shape in spec.shapes().items():
        obj=scene.objects[key]
        old=obj.data.name
        require(obj.active_material.name==revise.C09.name,key+' material')
        revise.integrate.fit(obj,shape,obj.active_material,tiles,2048)
        obj.data.name=old
    for tag in ('C21','C22'):
        scene[tag+' revision']='V88'
        scene[tag+' parent']=spec.V87
    bpy.data.texts.new(TITLE).write(
        'TEJAS Mk1    /    V88    /    Vacant seat and footwell study\n\n'
        'V87 with a doubled pilot-left lap fold and backing, a reshaped centre boot,\n'
        'and quieter finishes on the centre cushion, toe pads and heel inserts.\n'
        'The webbing, boot and pedals are fixed visual details.\n'
        'See production/evidence/cockpit-21/README.md for the comparison.\n')
    bpy.context.view_layer.update()
    revise.seat_adapter.check(scene)


def main():
    source=scratch(bpy.data.filepath)
    folder,dest=map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and source.is_file() and source.stat().st_nlink==1 and
            digest(source)==digest(spec.SOURCE)==spec.V87 and source!=spec.SOURCE,'isolated V87')
    require(dest.suffix=='.blend' and dest.parent.is_dir() and
            not dest.exists() and not dest.is_symlink(),'fresh output')
    scene=bpy.context.scene
    require(scene.get('C20 revision')=='V87' and TITLE not in bpy.data.texts,'source labels')
    install(scene,read(folder,spec.source()),folder)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=False,
            compress=True)=={'FINISHED'},'save')
    require(digest(source)==digest(spec.SOURCE)==spec.V87,'V87 changed')
    print('V88',dest.name,dest.stat().st_size,digest(dest),flush=True)


if __name__=='__main__':
    main()
