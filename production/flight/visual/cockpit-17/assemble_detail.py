"""Apply the nine mesh edits, two tapered piping sections and selected finishes to V85."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import bpy
import OpenImageIO as oiio

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import cabin_parts as spec
from cabin_parts import require
import revise,trim
from revise import digest,scratch

TITLE='V86 • Console edges and seat casing'


def saved():
    prior=json.loads((spec.PARENT/'manifest.json').read_text(encoding='utf8'))
    require(prior['aircraft_sha256']==spec.V85==digest(spec.SOURCE),'published V85')
    return prior


def plans(folder,parent):
    data=json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    spec.tables(data['tiles'])
    sheets=data['sheets']
    require(sheets.keys()==spec.FILES.keys(),'finish groups')
    spec.tile_counts(sheets)
    for family,keys in spec.FILES.items():
        g=sheets[family]
        require(set(g['changed_channels'])==set(spec.AREAS[family]),'altered regions')
        require(g['original']=={k:parent['maps'][family][k] for k in keys} and
                set(g['files'])==set(g['original'])==set(keys),family)
        for key in keys:
            f=scratch(folder/(key+'.png'))
            require(digest(f)==g['files'][key],key)
            reader=oiio.ImageInput.open(str(f))
            require(reader is not None,key+' decode')
            try:
                spec.exact_page(key,reader.read_image(format=oiio.UINT8))
            finally:
                reader.close()
            require((g['original'][key]==g['files'][key])==(key=='tj_c11_trim'),
                    'colour and response '+key)
    return data


def update_images(folder,sheets):
    for family,info in sheets.items():
        for key,old_id in info['original'].items():
            path=scratch(folder/(key+'.png'))
            old=bpy.data.images[path.name]
            raw=path.read_bytes()
            require(old.users==1 and len(old.packed_files)==1 and
                    sha256(old.packed_file.data).hexdigest()==old_id and
                    sha256(raw).hexdigest()==info['files'][key],key+' identity')
            if info['files'][key]==old_id:
                continue
            new=bpy.data.images.load(str(path),check_existing=False)
            require(tuple(old.size)==tuple(new.size) and old.filepath=='//Textures/'+path.name,key)
            new.colorspace_settings.name=old.colorspace_settings.name
            new.filepath_raw=old.filepath
            new.pack(data=raw,data_len=len(raw))
            old.user_remap(new)
            require(old.users==0 and new.users==1,key+' use')
            bpy.data.images.remove(old)
            new.name=path.name


def taper(scene):
    for name in spec.PIPING:
        obj=scene.objects[name]
        require(obj.type=='CURVE' and obj.data.users==1 and
                len(obj.data.splines)==1,name+' curve')
        points=obj.data.splines[0].points
        require(len(points)==3 and abs(points[1].radius-1)<1.e-6 and
                abs(abs(points[1].co.y)-.27)<1.e-6,name+' original centre')
        points[1].radius=spec.TAPER


def install(scene,data):
    controls,_,seat,cloth=spec.parts()
    tables=spec.tables(data['tiles'])
    for key,shape in spec.patches(controls,seat,cloth).items():
        obj=scene.objects[key]
        mesh_name=obj.data.name
        mat=obj.active_material
        if key in spec.FITTINGS:
            require(mat.name==revise.build.MATERIAL,key)
            revise.build.install(obj,shape,mat,tables['C08'],2048)
            obj.data.polygons.foreach_set('use_smooth',shape.smooth)
            obj.data.update()
        elif key in spec.SOFT:
            require(mat.name==revise.C09.name,key)
            revise.integrate.fit(obj,shape,mat,tables['C09'],2048)
        else:
            require(mat.name==trim.C10.name,key)
            trim.fit(obj,shape,mat,tables['C10'],1024,trim.C10)
        obj.data.name=mesh_name
    taper(scene)


def main():
    src=scratch(bpy.data.filepath)
    folder,dest=map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(bpy.app.background and src.is_file() and src.stat().st_nlink==1 and
            digest(src)==spec.V85 and src!=spec.SOURCE,'isolated parent required')
    require(not dest.exists() and not dest.is_symlink() and dest.suffix=='.blend'
            and dest.parent.is_dir(),'fresh output required')
    scene=bpy.context.scene
    require(scene.get('C15 revision')=='V85' and TITLE not in bpy.data.texts,'unexpected scene')
    data=plans(folder,saved())
    update_images(folder,data['sheets'])
    install(scene,data)
    for tag in ('C17','C18'):
        scene[tag+' revision']='V86'
        scene[tag+' parent']=spec.V85
    bpy.data.texts.new(TITLE).write(
        'TEJAS Mk1    /    V86    /    Visual study\n\n'
        'The complete V85 aircraft with stepped console returns, tapered piping and casing trim.\n'
        'The right tray sits proud of its skirt. Both used to share one plane.\n'
        'Lower front shoulders on the seat expose more of the fixed banks on both sides.\n'
        'Look down from the pilot eye for the lap webbing and cushion. Open the canopy at frame 73.\n'
        'The finishes and small details are artistic estimates. No new bindings.\n'
        'See production/evidence/cockpit-17/README.md for evidence and limitations.\n')
    bpy.context.view_layer.update()
    revise.seat_adapter.check(scene)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=False,
            compress=True)=={'FINISHED'},'save')
    require(digest(src)==digest(spec.SOURCE)==spec.V85,'input changed')
    print('V86',dest.name,dest.stat().st_size,digest(dest),flush=True)


if __name__=='__main__':
    main()
