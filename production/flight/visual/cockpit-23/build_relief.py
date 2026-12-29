"""V89 fixed cockpit detailing on a fresh copy of the V88 artwork."""
from pathlib import Path
import sys

import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import recesses as spec
from recesses import require
from assemble_detail import revise,scratch,digest

TITLE='V89 • Floor and right console'


def install(scene):
    study=spec.parts()[0]
    tiles={tuple(row[:2]):tuple(row[2:]) for row in spec.layout()}
    for key,shape in spec.changes(study).items():
        obj=scene.objects[key]
        old=obj.data.name
        require(obj.active_material.name==revise.build.MATERIAL,key+' material')
        revise.build.install(obj,shape,obj.active_material,tiles,2048)
        obj.data.polygons.foreach_set('use_smooth',shape.smooth)
        obj.data.update()
        obj.data.name=old
    for tag in ('C23','C24'):
        scene[tag+' revision']='V89'
        scene[tag+' parent']=spec.V88
    bpy.data.texts.new(TITLE).write(
        'TEJAS Mk1    /    V89    /    Console and floor details\n\n'
        'Complete V88 with shallow joints and fixings in both floor pans.\n'
        'The middle right panel has extra relief. A folded facing runs beside the switch tray.\n'
        'Original V88 images and motion preserved. All additions are fixed artwork.\n'
        'See production/evidence/cockpit-23/README.md for evidence and limitations.\n')
    bpy.context.view_layer.update()
    revise.seat_adapter.check(scene)


def main():
    source=scratch(bpy.data.filepath)
    dest=scratch(sys.argv[sys.argv.index('--')+1])
    require(bpy.app.background and source.is_file() and source.stat().st_nlink==1 and
            digest(source)==digest(spec.SOURCE)==spec.V88 and source!=spec.SOURCE,'isolated V88')
    require(dest.suffix=='.blend' and dest.parent.is_dir() and
            not dest.exists() and not dest.is_symlink(),'fresh output')
    scene=bpy.context.scene
    require(scene.get('C22 revision')=='V88' and TITLE not in bpy.data.texts,
            'expected V88 study')
    install(scene)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=False,
            compress=True)=={'FINISHED'},'save')
    require(digest(source)==digest(spec.SOURCE)==spec.V88,'V88 changed')
    print('V89',dest.name,dest.stat().st_size,digest(dest),flush=True)


if __name__=='__main__':
    main()
