"""Dress the right canopy return on a fresh local copy of V89."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import arch as spec
from arch import require
from assemble_detail import scratch,digest

TITLE='V90 • Right canopy lining'


def points(scene):
    local=scene.objects['TJ • Root'].matrix_world.inverted()
    lining=scene.objects[spec.LINER]
    require(lining.parent==scene.objects[spec.CANOPY],spec.LINER)
    matrix=local@lining.matrix_world
    return [tuple(1000*x for x in matrix@v.co) for v in lining.data.vertices]


def signature(obj):
    require(obj.name==spec.PART and obj.parent.name==spec.CANOPY and
            tuple(s.name for s in obj.material_slots)==spec.FINISHES and
            all(s.link=='OBJECT' for s in obj.material_slots) and
            tuple(m.type for m in obj.modifiers)==('BEVEL','WEIGHTED_NORMAL') and
            len(obj.data.uv_layers)==len(obj.vertex_groups)==0 and obj.data.users==1 and
            obj.data.shape_keys is None and not obj.animation_data and
            not obj.data.has_custom_normals,'unexpected V89 hardware')


def install(scene,lower_only=False):
    require(scene.frame_current==1 and TITLE not in bpy.data.texts and
            scene.get('C24 revision')=='V89','V89 parked')
    shape,split=spec.addition(points(scene),lower_only=lower_only)
    obj=scene.objects[spec.PART]
    signature(obj)
    mesh=obj.data
    n=len(mesh.vertices)
    require((n,len(mesh.polygons))==(624,390),'unexpected geometry')
    matrix=obj.matrix_world.inverted()@scene.objects['TJ • Root'].matrix_world
    vertices=[tuple(v.co) for v in mesh.vertices]+[matrix@(Vector(v)*.001) for v in shape.vertices]
    faces=[list(p.vertices) for p in mesh.polygons]+[[i+n for i in f] for f in shape.faces]
    slots=[p.material_index for p in mesh.polygons]+[spec.SLOT[k] for k,_ in shape.patches]
    smooth=[p.use_smooth for p in mesh.polygons]+shape.smooth
    # Preserve the data owner, parent, object overrides and the existing
    # bevel and weighted normal settings. No extra children or materials.
    mesh.clear_geometry()
    mesh.from_pydata(vertices,[],faces)
    mesh.update(calc_edges=True)
    require(not mesh.validate(verbose=True),'invalid addition')
    mesh.polygons.foreach_set('material_index',slots)
    mesh.polygons.foreach_set('use_smooth',smooth)
    mesh.update()
    signature(obj)
    require([p.material_index for p in mesh.polygons]==slots,'slot order')
    for label in ('C25','C26'):
        scene[label+' revision']='V90'
        scene[label+' parent']=spec.V89
    bpy.data.texts.new(TITLE).write(
        'TEJAS Mk1    /    V90    /    Right canopy return\n\n'
        'V89 with the raised facing below the right mirror and a short stepped channel above it.\n'
        'The original arch fasteners, mirror finish and glass remain.\n'
        'The placement on the moving side follows this model. The video only shows it closed.\n'
        'See production/evidence/cockpit-25/README.md for the source and limits.\n')
    bpy.context.view_layer.update()
    print('Added',shape.triangles(),'source triangles',split,len(shape.solids)-split,'shells',flush=True)


def main():
    initial=scratch(bpy.data.filepath)
    dest=scratch(sys.argv[sys.argv.index('--')+1])
    require(bpy.app.background and '--disable-autoexec' in sys.argv and
            initial.stat().st_nlink==1 and initial!=spec.SOURCE and
            digest(initial)==digest(spec.SOURCE)==spec.V89,'separate V89 input')
    require(dest.suffix=='.blend' and dest.parent.is_dir() and not dest.exists()
            and not dest.is_symlink(),'fresh local output')
    install(bpy.context.scene)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=False,
            compress=True)=={'FINISHED'},'save')
    require(digest(initial)==digest(spec.SOURCE)==spec.V89,'V89 changed')
    print('V90',dest.name,dest.stat().st_size,digest(dest),flush=True)


if __name__=='__main__':
    main()
