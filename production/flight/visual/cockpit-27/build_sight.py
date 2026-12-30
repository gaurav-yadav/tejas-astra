"""Apply the selected V91 shapes on a private copy of the whole V90."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import sight as spec
from sight import require
from assemble_detail import revise,scratch,digest

TITLE='V91 • Console sightline and footwells'


def adjust(scene,cloth):
    root=scene.objects['TJ • Root']
    previous=spec.inherited()
    for name,form in cloth.parts.items():
        obj=scene.objects[name]
        require(obj.parent==root and obj.data.users==1 and not obj.modifiers and
                not obj.data.shape_keys and obj.active_material.name==revise.C09.name and
                [tuple(p.vertices) for p in obj.data.polygons]==form.faces,name)
        matrix=obj.matrix_world.inverted()@root.matrix_world
        old=previous.parts[name].vertices
        for i,(v,pt,target) in enumerate(zip(obj.data.vertices,old,form.vertices,strict=True)):
            require((v.co-matrix@(Vector(pt)*.001)).length<1.e-6,(name,i))
            if pt!=target:
                v.co=matrix@(Vector(target)*.001)
        obj.data.update()


def install(scene):
    require(scene.frame_current==1 and TITLE not in bpy.data.texts and
            scene.get('C26 revision')=='V90' and
            scene.get('C08 appearance')==spec.APPROVED,'expected V90 parked')
    study,_,cloth=spec.parts()
    adjust(scene,cloth)
    tiles={tuple(row[:2]):tuple(row[2:]) for row in spec.prior.previous.layout()}
    for key in spec.WELLS:
        obj=scene.objects[key]
        shape=study.parts[key.removeprefix(spec.P)]
        old=obj.data.name
        require(obj.active_material.name==revise.build.MATERIAL,key+' material')
        revise.build.install(obj,shape,obj.active_material,tiles,2048)
        obj.data.polygons.foreach_set('use_smooth',shape.smooth)
        obj.data.update()
        obj.data.name=old
    for tag in ('C27','C28'):
        scene[tag+' revision']='V91'
        scene[tag+' parent']=spec.V90
    bpy.data.texts.new(TITLE).write(
        'TEJAS Mk1    /    V91    /    Console sightline and footwells\n\n'
        'The front of the right bolster rolls down beside the existing dial group.\n'
        'Folded shoulders above the two lateral highlights frame the original tread faces.\n'
        'The panels, instruments, canopy and exterior are retained from V90.\n'
        'The seat profile and shoulder shapes are visual estimates.\n'
        'See production/evidence/cockpit-27/README.md for evidence.\n')
    bpy.context.view_layer.update()
    revise.seat_adapter.check(scene)


def main():
    source=scratch(bpy.data.filepath)
    dest=scratch(sys.argv[sys.argv.index('--')+1])
    require(bpy.app.background and '--disable-autoexec' in sys.argv and
            source.is_file() and source.stat().st_nlink==1 and
            digest(source)==digest(spec.SOURCE)==spec.V90 and source!=spec.SOURCE,'isolated V90')
    require(dest.suffix=='.blend' and dest.parent.is_dir() and
            not dest.exists() and not dest.is_symlink(),'fresh output')
    install(bpy.context.scene)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=False,
            compress=True)=={'FINISHED'},'save')
    require(digest(source)==digest(spec.SOURCE)==spec.V90,'parent changed')
    print('V91',dest.name,dest.stat().st_size,digest(dest),flush=True)


if __name__=='__main__':
    main()
