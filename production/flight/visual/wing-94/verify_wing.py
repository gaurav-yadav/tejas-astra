"""Offline V93/V94 comparisons. Read saved copies only. No game runtime checks."""
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from slats import ART, BAND, CAMERAS, PANELS, ROOT, SHIFT, SWEEP, TRAVEL, V93, check, digest

ROOT_OBJ = 'TJ • Root'
WINGS = {'SM_TJ_Wing_'+s for s in 'LR'}
SLATS = {'SM_TJ_Slat'+p+'_'+s for p in PANELS for s in 'LR'}
CTLS = {'CTRL_TJ_Slats_'+s for s in 'LR'}
NEW = SLATS | CTLS | {k.replace('CTRL', 'FRAME') for k in CTLS} | set(CAMERAS)
REMOVED = {'SM_TJ_Leading'+k+'_'+s for s in 'LR' for k in ('Joint1','Joint15','Break16','Break24')}


def sequence_hash(data):
    return sha256(json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest()


def original_geometry(scene, names):
    """Compare inherited mesh coordinates, corner indices, materials and UVs."""
    h = sha256()
    for key in names:
        o = scene.objects[key]
        h.update(str((key, o.type, o.parent and o.parent.name, o.data and o.data.name,
                      [m.material and m.material.name for m in o.material_slots],
                      [(m.name, m.type) for m in o.modifiers])).encode())
        if o.type != 'MESH' or key in WINGS:
            continue
        mesh = o.data

        def add(items, prop, count=1, dtype=np.int32):
            array = np.empty(count*len(items), dtype=dtype)
            items.foreach_get(prop, array)
            h.update(array.tobytes())

        add(mesh.vertices, 'co', 3, np.float32)
        add(mesh.loops, 'vertex_index')
        add(mesh.polygons, 'loop_start')
        add(mesh.polygons, 'material_index')
        for uv in mesh.uv_layers:
            h.update(uv.name.encode())
            add(uv.uv, 'vector', 2, np.float32)
    return h.hexdigest()


def skin(scene, side, old):
    """Hash all eight paint coordinates for each loop on the original moving patches."""
    names = ['SM_TJ_Wing_'+side] if old else sorted(n for n in SLATS if n.endswith(side))
    faces = []
    for name in names:
        obj = scene.objects[name]
        mesh = obj.data
        check(obj.active_material.name == 'M_TJ_V1_SkinWingPrint', name+' print')
        check(len(mesh.uv_layers) == 8 and mesh.uv_layers.active.name == 'UV_Base', name+' UV')
        for poly in mesh.polygons:
            if poly.material_index != 0:
                continue
            corners = [mesh.uv_layers[BAND].uv[i].vector for i in poly.loop_indices]
            if not all(.04999 <= u <= .95001 and .16599 <= v <= .83401 for u,v in corners):
                continue
            faces.append(sorted(tuple(tuple(layer.uv[i].vector) for layer in mesh.uv_layers)
                                for i in poly.loop_indices))
    check(len(faces) == 720, ('outer patches', side, len(faces)))
    return sequence_hash(sorted(faces))


def inherited_actions():
    acts = []
    for a in bpy.data.actions:
        if a.name.startswith('AN_TJ_Slats_'):
            continue
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        keys = [(tuple(p.co), tuple(p.handle_left), tuple(p.handle_right), p.interpolation)
                                for p in fc.keyframe_points]
                        acts.append((a.name, bag.slot_handle, fc.data_path, fc.array_index,
                                     fc.extrapolation, keys))
    check(len({a[0] for a in acts}) == 32, 'original actions')
    return sequence_hash(sorted(acts))


def record(scene, names):
    images = {i.name: [sha256(p.packed_file.data).hexdigest() for p in i.packed_files]
              for i in bpy.data.images if i.packed_files}
    check(len(images) == 118 and not bpy.data.libraries, 'packed images')
    check((scene.frame_current, scene.frame_start, scene.frame_end, scene.render.fps,
           scene.camera.name) == (1, 1, 673, 24, 'Review • Eye'), 'starting state')
    check(scene['C08 appearance'] == '6f1636a3dbb1178c903f386054362571816509d8', 'cockpit finish')
    # The fixed wing legitimately gains new material slots. Compare its original slots separately.
    others = sorted(set(names)-WINGS)
    h = original_geometry(scene, others)
    base = [[m.material.name for m in scene.objects[key].material_slots[:4]] for key in sorted(WINGS)]
    return dict(inherited=h, wing_materials=base, packed_images=len(images),
                packed_bytes=sequence_hash(images), inherited_actions=inherited_actions(),
                uv_signatures={side: skin(scene, side, not SLATS.issubset(scene.objects.keys()))
                               for side in 'LR'})


def timeline(scene, names, with_slats):
    objs = [scene.objects[n] for n in names]
    h = sha256()
    values = {}
    for tick in range(1, 674):
        scene.frame_set(tick)
        mat = np.empty(16*len(scene.objects), np.float32)
        scene.objects.foreach_get('matrix_world', mat)
        if tick == 1:
            indices = {obj.name: i for i,obj in enumerate(scene.objects)}
            order = np.array([indices[key] for key in names])
        h.update(mat.reshape((-1,16))[order].tobytes())
        h.update(bytes(f for o in objs for f in (o.hide_render, o.hide_viewport, o.visible_get())))
        if with_slats:
            left, right = [scene.objects['CTRL_TJ_Slats_'+s] for s in 'LR']
            f = left.rotation_euler.x/TRAVEL
            check(-1.e-6 <= f <= 1.000001 and abs(right.rotation_euler.x/TRAVEL-f)<1.e-6, tick)
            check(abs(left.location.x+SHIFT*f)<1.e-6 and abs(right.location.x-SHIFT*f)<1.e-6, tick)
            values[tick] = f
    scene.frame_set(1)
    if with_slats:
        for (a, x), (b, y) in zip(SWEEP, SWEEP[1:]):
            check(abs(values[a]-x)<1.e-6 and abs(values[b]-y)<1.e-6, (a,b))
            v = [values[i] for i in range(a, b+1)]
            check(min(v) >= min(x,y)-1.e-6 and max(v) <= max(x,y)+1.e-6, (a,b,'overshoot'))
            check(all((u-w)*(x-y) >= -1.e-6 for u,w in zip(v,v[1:])), (a,b,'reversal'))
        check(max(abs(values[i]-values[794-i]) for i in range(349,374))<1.e-5, 'pose pairs')
    return h.hexdigest()

def geom(o, graph):
    ob = o.evaluated_get(graph)
    m = ob.data
    return ([v.co.copy() for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles])


def bvh(v, f):
    return BVHTree.FromPolygons(v, f, all_triangles=True)


def collisions(vs, fs):
    tree = bvh(vs, fs)
    return [(i,j) for i,j in tree.overlap(tree) if i < j and not set(fs[i]).intersection(fs[j])]


def wing_state(scene):
    graph = bpy.context.evaluated_depsgraph_get()
    flat = {}
    for name in sorted(WINGS):
        raw = scene.objects[name]
        for mode, o in [('raw',raw), ('evaluated',raw.evaluated_get(graph))]:
            f = [list(t.center) for t in o.data.loop_triangles if t.area < 1.e-12]
            flat[name+' '+mode] = sorted([tuple(round(t,5) for t in v) for v in f])
    return flat


def clearance(scene):
    """Evaluate the original playback, half-frame samples and reverse scrub."""
    graph = bpy.context.evaluated_depsgraph_get()
    local = {n:geom(scene.objects[n],graph) for n in SLATS}
    fixed = {}
    root = scene.objects[ROOT_OBJ]
    for key in sorted(SLATS | WINGS):
        obj = scene.objects[key]
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        check(all(e.is_manifold and e.is_contiguous for e in bm.edges), key+' manifold')
        check(bm.calc_volume(signed=True) > 0, key+' winding')
        bm.free()
        verts, faces = geom(obj, graph)
        hits = collisions(verts, faces)
        check(not hits, (key,'self intersections',hits[:3]))
        if key in SLATS:
            check(not obj.modifiers and not obj.hide_render and obj.visible_get(), key)
            check(obj.parent.name == 'CTRL_TJ_Slats_'+key[-1], key+' control')
            check(min(t.area for t in obj.data.loop_triangles) > 1.e-10, key+' collapsed')
        else:
            check(obj.parent == root, key)
    for side in 'LR':
        ctrl = scene.objects['CTRL_TJ_Slats_'+side]
        check(ctrl.parent.name == 'FRAME_TJ_Slats_'+side and ctrl.parent.parent == root, side)
        check(ctrl.animation_data.action.name == 'AN_TJ_Slats_'+side, side)
        check(set(c.name for c in ctrl.children) == {n for n in SLATS if n.endswith(side)}, side)
        for item in ('Wing','TipGlass','V1_SkinWing','V8_CoverInner','V8_CoverOuter'):
            name = 'SM_TJ_'+item+'_'+side
            ob = scene.objects[name]
            vs, fs = geom(ob, graph)
            base = root.matrix_world.inverted()@ob.matrix_world
            fixed[name] = bvh([base@v for v in vs],fs)
    # Near the slats the wing assembly is fixed in root space. Rigid slats
    # have no modifiers, so only their object transforms vary with the keys.
    checkpoints = [i/4 for i in range(349*4,373*4+1)]
    checkpoints += [i/4 for i in range(445*4,421*4-1,-1)]
    checkpoints += [1, 97, 121, 145, 217, 265, 313, 337, 397, 469, 505, 541, 565,
                    601, 625, 641, 657, 673]
    delta = {}
    stops = {}
    pairs = 0
    for tick in checkpoints:
        scene.frame_set(int(tick), subframe=tick-int(tick))
        inverse = root.matrix_world.inverted()
        trees = {}
        for name, (vs, fs) in local.items():
            tr = inverse@scene.objects[name].matrix_world
            check(max(abs(x-1.) for x in tr.to_scale())<2.e-6, 'scale')
            now = [tr@v for v in vs]
            trees[name] = bvh(now,fs)
            if tick in (1, 349, 373, 397, 421, 445, 673):
                if tick in (1,349,445,673):
                    check(max((p-q).length for p,q in zip(now,vs)) < 4.e-6, 'reseat')
                else:
                    if tick == 373:
                        stops[name] = tr.copy()
                    else:
                        check(max(abs(w) for line in (tr-stops[name]) for w in line) < 2.e-6, 'hold')
                    mesh = scene.objects[name].data
                    nose = {l.vertex_index for l in mesh.loops
                            if abs(mesh.uv_layers[BAND].uv[l.index].vector.y-.5)<1.e-6
                            and mesh.uv_layers[BAND].uv[l.index].vector.x>.03}
                    drop = [(vs[k]-now[k]).z for k in nose]
                    check(len(nose) == 13 and min(drop) > 0, name+' nose direction')
                    delta[name] = [round(min(drop),5),round(max(drop),5)]
            for other, target in fixed.items():
                if name[-1] == other[-1]:
                    pairs += 1
                    check(not trees[name].overlap(target), (name,other,tick))
        for p,q in combinations(sorted(trees),2):
            if p[-1] == q[-1]:
                pairs += 1
                check(not trees[p].overlap(trees[q]), (p,q,tick))
        for panel in PANELS:
            a,b = (inverse@scene.objects['SM_TJ_Slat'+panel+'_'+s].matrix_world for s in 'LR')
            check(max(abs(a[r][c] - (-1 if (r==1) != (c==1) else 1)*b[r][c])
                      for r in range(4) for c in range(4)) < 4.e-6, ('mirror',tick))
    scene.frame_set(1)
    return dict(pose_checks=len(checkpoints), pairs=pairs, contacts=0, neighbours=sorted(fixed),
                sampled_frames=checkpoints, model_nose_drop_at_397=delta)


def main():
    check(bpy.app.background and {'--factory-startup', '--disable-autoexec'}<=set(sys.argv),
          'isolated session')
    src = Path(bpy.data.filepath)
    trial, result = (Path(f).absolute() for f in sys.argv[sys.argv.index('--')+1:])
    for path in (src,trial,result):
        check(path == path.resolve() and path.is_relative_to(ROOT/'.research'), path)
    check(not result.exists() and not result.is_symlink() and result.suffix == '.json', 'report path')
    check(digest(src) == digest(ART/'Tejas-Mk1-V93.blend') == V93, 'parent')
    sha = digest(trial)
    parent = bpy.context.scene
    base = set(parent.objects.keys())
    names = sorted(base-REMOVED)
    check(len(base) == 776 and len(names) == 768, 'V93 objects')
    parent_record = record(parent,names)
    old_faces = wing_state(parent)
    print('V93 snapshot ready',flush=True)
    history = timeline(parent,names,False)
    print('V93 timeline ready',flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(trial), use_scripts=False, load_ui=False)
    s = bpy.context.scene
    check(s['W94 parent'] == V93 and s['W94 revision'] == 'V94', 'lineage')
    check(set(s.objects.keys()) == set(names)|NEW, 'inventory')
    saved = record(s,names)
    check(parent_record == saved, ('inherited data', [k for k in saved if parent_record[k]!=saved[k]]))
    check(wing_state(s) == old_faces, 'inherited wing degeneracies changed')
    check(len(bpy.data.actions) == 34, 'actions')
    check(all(s.objects[n].type == 'CAMERA' for n in CAMERAS), 'inspection cameras')
    print('V94 snapshot matches',flush=True)
    geo = clearance(s)
    print('Clearance checks',geo['pairs'],flush=True)
    check(history == timeline(s,names,True), 'motion, visibility or inherited transforms')
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in s.objects if o.type == 'MESH']
    result_data = dict(aircraft_sha256=sha, v93=V93, blender=bpy.app.version_string,
                       objects=len(s.objects), mesh_objects=len(meshes), camera=s.camera.name,
                       actions=len(bpy.data.actions), old_action_count=32,
                       original_mesh_triangles=sum(len(o.data.loop_triangles) for o in meshes),
                       evaluated_mesh_triangles=sum(len(o.evaluated_get(graph).data.loop_triangles)
                                                   for o in meshes),
                       added=sorted(NEW), retired=sorted(REMOVED),
                       inherited_timeline=history, inherited_objects=len(names), frames=673,
                       clearance=geo, inherited_flat_triangles=old_faces, **saved)
    check(digest(src) == V93 and digest(trial) == sha, 'file changed')
    with result.open('x', encoding='utf8') as out:
        json.dump(result_data, out, indent=2, sort_keys=True)
        out.write('\n')
    print('V94 verified',sha,flush=True)


if __name__ == '__main__':
    main()
