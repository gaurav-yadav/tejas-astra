"""C31 evidence. Compare a V92 copy with a separate saved end-trim study."""
from array import array
from hashlib import sha256
from pathlib import Path
import json
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd().resolve()
sys.path.insert(0, str(HERE))
from sill_ends import NAME, V92, check, verify, digest


def record(scene):
    """Fingerprint inherited local vertex positions, faces, UVs and assignments."""
    def channel(items, attr, width, kind, h):
        if not len(items):
            return
        a = array(kind, [0]) * (len(items)*width)
        items.foreach_get(attr, a)
        h.update(a.tobytes())

    meshes = {}
    elements = {}
    for obj in scene.objects:
        if obj.name == NAME:
            continue
        elements[obj.name] = (obj.type, obj.parent.name if obj.parent else None,
                              tuple(m.material.name if m.material else None for m in obj.material_slots),
                              tuple(c.name for c in obj.users_collection))
        if obj.type != 'MESH':
            continue
        mesh = obj.data
        h = sha256()
        channel(mesh.vertices, 'co', 3, 'f', h)
        channel(mesh.loops, 'vertex_index', 1, 'i', h)
        channel(mesh.polygons, 'loop_total', 1, 'i', h)
        channel(mesh.polygons, 'material_index', 1, 'i', h)
        for layer in mesh.uv_layers:
            h.update(layer.name.encode())
            channel(layer.data, 'uv', 2, 'f', h)
        meshes[obj.name] = h.hexdigest()
    packed = {im.name: [sha256(p.packed_file.data).hexdigest() for p in im.packed_files]
              for im in bpy.data.images if len(im.packed_files)}
    return dict(objects=elements, meshes=meshes, packed=packed)


def cameras(scene):
    """Test the two small openings and their mirrored counterparts at frame 1."""
    scene.frame_set(1)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    proof = ROOT/'production/evidence/cockpit-19/captures.json'
    poses = json.loads(proof.read_text(encoding='utf8'))['pairs']
    result = {}
    for name, rect in (('elbowL', (958, 80, 1029, 128)), ('postL', (433, 116, 457, 158))):
        cfg = poses[name+'.day']['settings']
        w, h = cfg['size']
        f = cfg['lens']*w/36.
        mat = Matrix(cfg['pose'])
        check(cfg['frame'] == 1 and w == 1512, 'camera')
        left, top, right, bottom = rect
        for side in (1, -1):
            eye = mat.translation.copy()
            eye.y *= side
            key = name[:-1] + ('L' if side == 1 else 'R')
            hits = {}
            for y in range(top, bottom):
                for x in range(left, right):
                    d = Vector(((x+.5-w/2)/f, (h/2-y-.5)/f, -1))
                    ray = mat.to_3x3() @ d.normalized()
                    ray.y *= side
                    ok, _, _, _, obj, _ = scene.ray_cast(dg, eye, ray, distance=4.)
                    first = obj.name if ok else 'clear'
                    hits[first] = hits.get(first, 0) + 1
            result[key] = hits
    return result


def geometry(obj, graph, space):
    ev = obj.evaluated_get(graph)
    matrix = space @ ev.matrix_world
    data = ev.to_mesh()
    try:
        data.calc_loop_triangles()
        return ([matrix @ v.co for v in data.vertices],
                [tuple(t.vertices) for t in data.loop_triangles])
    finally:
        ev.to_mesh_clear()


def tree(points, triangles):
    return BVHTree.FromPolygons(points, triangles, all_triangles=True)


def contacts(scene):
    scene.frame_set(1)
    graph = bpy.context.evaluated_depsgraph_get()
    root = scene.objects['TJ • Root']
    local = root.matrix_world.inverted()
    cap = scene.objects['CTRL_TJ_Canopy']
    initial = cap.matrix_world.inverted() @ root.matrix_world
    moving = set(cap.children_recursive)
    ends = scene.objects[NAME]
    bm = bmesh.new()
    bm.from_mesh(ends.data)
    check(all(e.is_manifold and e.is_contiguous for e in bm.edges), 'open or reversed edge')
    volume = bm.calc_volume(signed=True)
    check(volume > 0, 'normals')
    bm.free()
    points, triangles = geometry(ends, graph, local)
    strip = tree(points, triangles)
    pieces = {}
    fixed = {}
    for obj in scene.objects:
        if obj == ends or obj.type not in ('MESH', 'CURVE') or obj.hide_render or not obj.name.startswith('SM_TJ_'):
            continue
        if obj not in moving:
            m = local @ obj.matrix_world
            box = [m @ Vector(v) for v in obj.bound_box]
            if (max(v.x for v in box) < 3.46 or min(v.x for v in box) > 3.51 or
                    max(v.z for v in box) < 2.34 or min(v.z for v in box) > 2.36 or
                    max(abs(v.y) for v in box) < .38):
                continue
        vs, ts = geometry(obj, graph, local)
        if not ts:
            continue
        body = tree(vs, ts)
        if obj in moving:
            pieces[obj.name] = (body, cap.matrix_world.inverted() @ obj.matrix_world)
        elif body.overlap(strip):
            fixed[obj.name] = len(body.overlap(strip))
    expected = {'SM_TJ_'+k+'_'+s for k in ('Sill', 'In_SillLiner') for s in 'LR'}
    check(set(fixed) == expected, fixed)
    check('SM_TJ_CanopyArchLiner' in pieces and 'SM_TJ_CanopyFlange_R' in pieces, 'canopy parts')
    frames = [1] + [step/2 for step in range(50,291)] + [193,241,337,565,601,673]
    worst = 0
    for f in frames:
        scene.frame_set(int(f), subframe=f%1)
        inv = cap.matrix_world.inverted()
        xform = initial.inverted() @ inv @ root.matrix_world
        probe = tree([xform @ p for p in points], triangles)
        for name, (part, fixed_transform) in pieces.items():
            live = inv @ scene.objects[name].matrix_world
            worst = max(worst, max(abs(n) for row in (live-fixed_transform) for n in row))
            check(not probe.overlap(part), (name, f))
    check(worst < .00001, 'moving transform')
    return dict(poses=len(frames), moving=sorted(pieces), fixed=fixed, overlaps=0,
                largest_local_transform_delta=worst, volume=volume)


def main():
    src = Path(bpy.data.filepath)
    variant, out = map(lambda p: Path(p).absolute(), sys.argv[sys.argv.index('--')+1:])
    check(bpy.app.background and '--disable-autoexec' in sys.argv, 'isolated process')
    for p in (src, variant, out):
        check(p.resolve() == p and p.is_relative_to(ROOT/'.research'), p)
    check(out.suffix == '.json' and not out.exists() and not out.is_symlink(), 'fresh report')
    check(digest(src) == V92 and src != variant and variant.suffix == '.blend', 'source')
    first = bpy.context.scene
    check(NAME not in first.objects, 'initial')
    before = cameras(first)
    old = record(first)
    stamp = digest(variant)
    check(bpy.ops.wm.open_mainfile(filepath=str(variant), load_ui=False, use_scripts=False) == {'FINISHED'},
          'reopen')
    scene = bpy.context.scene
    verify(scene)
    after = cameras(scene)
    check(not bpy.data.libraries and record(scene) == old, 'inherited data')
    for key, rays in before.items():
        check(rays.get('clear',0) > 0 and after[key].get('clear',0) == 0 and
              after[key].get(NAME,0) >= rays['clear'], key)
    sweep = contacts(scene)
    check(digest(src) == V92 and digest(variant) == stamp, 'input changed')
    proof = dict(original=V92, study=stamp, before=before, after=after,
                 inherited={k:len(obj) for k,obj in old.items()}, sweep=sweep,
                 script=digest(Path(__file__)), build=digest(HERE/'sill_ends.py'))
    with out.open('x',encoding='utf8') as f:
        json.dump(proof,f,indent=2,sort_keys=True,allow_nan=False)
        f.write('\n')
    print('PASS C31', proof['inherited'], sweep['poses'], len(sweep['moving']), flush=True)


if __name__ == '__main__':
    main()
