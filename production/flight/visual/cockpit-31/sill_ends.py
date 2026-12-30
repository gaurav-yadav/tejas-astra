"""C31 · Short fixed returns at the front of the V92 inner window sills.

All coordinates describe game artwork in the aircraft's model space. Sizes
and profile are provisional. Build in a fresh project-local copy only.
"""
from hashlib import sha256
from pathlib import Path
import sys

V92 = 'e51912b08597b75c39e12c7ddcf3dbf69ee38bb29751d6dcd543c53e1ba71982'
NAME = 'SM_TJ_In_SillEnds'
SEAL = 'M_TJ_Seal'


def check(ok, label):
    if not ok:
        raise ValueError('C31: ' + str(label))


def digest(path):
    with path.open('rb') as f:
        return sha256(f.read()).hexdigest()


def geometry():
    """Fold the top edge of both short strips. Leave the moving seals alone."""
    verts, faces = [], []
    section = ((0, 0), (1, 0), (1, .88), (.94, .954), (.8, .988),
               (.5, 1), (.2, .988), (.06, .954), (0, .88))
    # Height falls to the sill at the nose of each strip. The full-height
    # liner would intersect the moving arch if extended here.
    stations = ((3472, 1, 2356.5), (3475, 1, 2355.9), (3490, .94, 2355.3),
                (3493.5, .84, 2353), (3497, .55, 2346.8))
    n = len(section)
    for side in (1, -1):
        first = len(verts)
        for x, scale, height in stations:
            for y, z in section:
                pos = (x, side * (388.5 + 6 * (y - .5) * scale),
                       2344 + (height - 2344) * z)
                verts.append(tuple(a * .001 for a in pos))
        last = first + (len(stations)-1) * n
        for base in range(first, last, n):
            for i in range(n):
                a, b = base + i, base + (i + 1) % n
                # Make the diagonal explicit along the tapered crown.
                faces.extend(((a, b, b + n)[::side], (a, b + n, a + n)[::side]))
        for base, sign in ((first, -side), (last, side)):
            faces.append(tuple(range(base, base + n))[::sign])
    return verts, faces


def verify(scene):
    obj = scene.objects[NAME]
    mesh = obj.data
    verts, faces = geometry()
    check(len(verts) == len(mesh.vertices) == 90 and
          len(faces) == len(mesh.polygons) == 148, 'inventory')
    check(obj.parent == scene.objects['TJ • Root'] and not obj.modifiers and
          not obj.animation_data and not obj.constraints and
          not obj.hide_render and not obj.hide_viewport, 'fixed object')
    check(len(mesh.materials) == 1 and mesh.materials[0].name == SEAL, 'seal')
    local = obj.parent.matrix_world.inverted() @ obj.matrix_world
    for point, expected in zip(mesh.vertices, verts, strict=True):
        check(max(abs(a - b) for a, b in zip(local @ point.co, expected)) < .000002, 'point')
    check([tuple(p.vertices) for p in mesh.polygons] == faces, 'winding')
    mesh.calc_loop_triangles()
    check(len(mesh.loop_triangles) == 172 and min(t.area for t in mesh.loop_triangles) > 1.e-9,
          'triangulation')


def build():
    import bpy
    scene = bpy.context.scene
    check(bpy.app.background and '--disable-autoexec' in sys.argv and
          not bpy.data.libraries and NAME not in bpy.data.objects, 'isolated process')
    given, = sys.argv[sys.argv.index('--') + 1:]
    root = Path.cwd().resolve()
    original = root / 'production/art/Tejas-Mk1/Tejas-Mk1-V92.blend'
    src, dst = Path(bpy.data.filepath), Path(given).absolute()
    for path in (src, dst):
        check(path == path.resolve() and path.is_relative_to(root / '.research') and
              path.suffix == '.blend', path)
    check(src.stat().st_nlink == 1 and digest(src) == V92 == digest(original), 'V92 source')
    check(dst.parent.is_dir() and not dst.exists() and not dst.is_symlink(), dst)
    verts, faces = geometry()
    data = bpy.data.meshes.new(NAME)
    data.from_pydata(verts, [], faces)
    check(not data.validate(verbose=False), 'mesh')
    for poly in data.polygons:
        n = poly.index % 74
        poly.use_smooth = n < 72 and 2 <= (n // 2) % 9 < 8
    data.materials.append(bpy.data.materials[SEAL])
    obj = bpy.data.objects.new(NAME, data)
    owner, = scene.objects['SM_TJ_In_SillLiner_L'].users_collection
    owner.objects.link(obj)
    obj.parent = scene.objects['TJ • Root']
    obj['C31'] = 'Fixed inner sill returns. Visual study on V92. Estimated profile.'
    bpy.context.view_layer.update()
    verify(scene)
    check(bpy.ops.wm.save_as_mainfile(filepath=str(dst), copy=True,
          relative_remap=False, compress=True) == {'FINISHED'}, 'save')
    check(digest(src) == digest(original) == V92, 'V92 preservation')
    print('C31', dst.name, dst.stat().st_size, digest(dst), flush=True)


if __name__ == '__main__':
    build()
