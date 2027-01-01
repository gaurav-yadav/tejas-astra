"""Separate the six V93 rolled strips on an isolated, complete aircraft copy.

Everything here is visual artwork. The pivot, deflection, hidden profiles
and frame numbers are choices for the Blender demonstration only.
"""
from hashlib import sha256
from math import radians, sin, cos, atan2, hypot
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

ROOT = Path(__file__).resolve().parents[4]
ART = ROOT/'production/art/Tejas-Mk1'
V93 = '1e1bc0a5880d66cd48444bf840cfe3c07412469267b93189e86c2033f2792f47'
BAND = 'UV_V16_Band'
PANELS = ('Inner', 'Middle', 'Outer')
SWEEP = ((1, 0), (97, 0), (145, .76), (217, .76), (313, 0),
         (349, 0), (373, 1), (421, 1), (445, 0),
         (469, 0), (541, .88), (625, .88), (657, 0), (673, 0))
TRAVEL = radians(19)
SHIFT = .014
RETURN = (0., .012, .036, .158, .305, .323, .353, .427, .538, .679, .718, .846, .978, 1.)
TREAD = 'M_TJ_W94_Rub'
BACK = 'M_TJ_V8_PaintedReturn'
LINE = 'M_TJ_Break'
SEAL = 'M_TJ_Seal'
WALL = 'M_TJ_Recess'


def check(ok, why):
    if not ok:
        raise ValueError('V94: '+str(why))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rub():
    """A softly mottled, rubbed band visible inside the extended strip."""
    check(not bpy.data.materials.get(TREAD), 'existing return material')
    m = bpy.data.materials.new(TREAD)
    if m.node_tree is None:
        m.use_nodes = True
    m.diffuse_color = (.32, .35, .36, 1)
    tree = m.node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Metallic'].default_value = .34
    bs.inputs['Roughness'].default_value = .46

    def node(t, x, y, label):
        n = tree.nodes.new('ShaderNode'+t)
        n.location = (x, y)
        n.label = label
        return n

    wire = tree.links.new
    uv = node('UVMap', -1130, 210, 'Fixed cove')
    uv.uv_map = 'UV_Base'
    scale = node('VectorMath', -912, 210, 'Along the sweep')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (230, 3.6, 1)
    wire(uv.outputs[0], scale.inputs[0])
    noise = node('TexNoise', -717, 210, 'Fine drag marks')
    wire(scale.outputs[0], noise.inputs[0])
    noise.inputs['Detail'].default_value = 3.
    noise.inputs['Scale'].default_value = 4.
    ink = node('ValToRGB', -490, 210, 'Soft, worn silver')
    ramp = ink.color_ramp
    ramp.elements[0].position, ramp.elements[0].color = .22, (.143, .166, .18, 1)
    ramp.elements[1].position, ramp.elements[1].color = .78, (.307, .343, .352, 1)
    # Broad, discontinuous changes of sheen dominate over the finer streaks.
    broad = node('VectorMath', -1120, -258, 'Wear patches')
    broad.operation = 'MULTIPLY'
    broad.inputs[1].default_value = (22., 1.2, 1.)
    wire(uv.outputs[0], broad.inputs[0])
    blot = node('TexNoise', -898, -271, 'Broken polish')
    wire(broad.outputs[0], blot.inputs[0])
    blot.inputs['Scale'].default_value = 2.3
    blot.inputs['Detail'].default_value = 4.5
    blot.inputs['Distortion'].default_value = .23
    grain = node('MixRGB', -683, -187, 'Subtle wear')
    grain.inputs[0].default_value = .22
    wire(blot.outputs[0], grain.inputs[1])
    wire(noise.outputs[0], grain.inputs[2])
    wire(grain.outputs[0], ink.inputs[0])
    parts = node('SeparateXYZ', -878, 610, 'Cove depth')
    wire(uv.outputs[0], parts.inputs[0])
    depth = node('ValToRGB', -618, 626, 'Darken the deep return')
    stops = depth.color_ramp.elements
    stops[0].position, stops[0].color = .04, (.94, .98, 1., 1.)
    stops[1].position, stops[1].color = .76, (.14, .18, .22, 1.)
    stops.new(.26).color = (1., 1., 1., 1.)
    stops.new(.52).color = (.69, .72, .74, 1.)
    wire(parts.outputs['Y'], depth.inputs[0])
    patina = node('MixRGB', -184, 455, 'Strip and shadow')
    patina.blend_type = 'MULTIPLY'
    patina.inputs[0].default_value = 1.
    wire(ink.outputs[0], patina.inputs[1])
    wire(depth.outputs[0], patina.inputs[2])
    wire(patina.outputs[0], bs.inputs['Base Color'])
    rough = node('MapRange', -457, -54, 'Change of sheen')
    wire(grain.outputs[0], rough.inputs['Value'])
    rough.inputs['To Min'].default_value, rough.inputs['To Max'].default_value = .389, .526
    wire(rough.outputs[0], bs.inputs['Roughness'])


def control(scene, side, first, last):
    """One swept frame per side. A small, mirrored slide clears the fixed tip."""
    sign = 1 if side == 'L' else -1
    x = sign*(last-first).normalized()
    fwd = x.cross(Vector((0, 0, 1))).normalized()
    up = fwd.cross(x)
    origin = first.lerp(last, .5) - .06*fwd - .29*up
    axes = Matrix((x, -fwd, up)).transposed().to_4x4()
    axes.translation = origin
    group, = scene.objects['CTRL_TJ_InnerEdge_'+side].users_collection

    def empty(prefix, parent):
        ob = bpy.data.objects.new(prefix+'_TJ_Slats_'+side, None)
        group.objects.link(ob)
        ob.parent = parent
        ob.empty_display_size = .085
        ob.empty_display_type = 'PLAIN_AXES'
        ob.rotation_mode = 'XYZ'
        return ob

    frame = empty('FRAME', scene.objects['TJ • Root'])
    frame.matrix_basis = axes
    ctl = empty('CTRL', frame)
    ctl['V94'] = 'Leading-edge display pose. Local X. Independent of rear edges. Travel estimated.'
    for tick, frac in SWEEP:
        ctl.location.x = -sign*frac*SHIFT
        ctl.keyframe_insert(data_path='location', index=0, frame=tick, group='Leading edge')
        ctl.rotation_euler.x = frac*TRAVEL
        ctl.keyframe_insert(data_path='rotation_euler', index=0, frame=tick, group='Leading edge')
    a = ctl.animation_data.action
    a.name = 'AN_TJ_Slats_'+side
    bag = a.layers[0].strips[0].channelbag(ctl.animation_data.action_slot)
    for curve in bag.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = 'BEZIER'
            key.handle_left_type = key.handle_right_type = 'AUTO_CLAMPED'
        curve.update()
    return ctl, frame.matrix_basis.inverted()


def decode(mesh):
    """Use the actual UV landmarks. Do not rely on bilateral vertex indices."""
    layer = mesh.loops.layers.uv[BAND]
    grid = {}
    faces = {}
    for f in mesh.faces:
        keys = []
        for l in f.loops:
            u, v = l[layer].uv
            if u < .02:
                break
            key = round((u-.05)/.3, 4), round((v-.5)/.334, 4)
            check(grid.setdefault(key, l.vert) == l.vert, 'ambiguous vertex')
            keys.append(key)
        else:
            if all(0 <= s <= 3 and -1 <= t <= 1 for s, t in keys):
                check(len(keys) == 4 and f.material_index == 0 and f.smooth, 'wing face')
                faces[f] = keys
    check(len(grid) == 1161 and len(faces) == 720, 'V93 rolled edge layout')
    return grid, faces


def material_index(mesh, name):
    for i, m in enumerate(mesh.materials):
        if m.name == name:
            return i
    mesh.materials.append(bpy.data.materials[name])
    return len(mesh.materials)-1


def finish(bm, mesh):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    check(all(e.is_manifold and e.is_contiguous for e in bm.edges), (mesh.name, 'shell'))
    check(bm.calc_volume(signed=True) > 0, (mesh.name, 'inside-out'))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    check(not mesh.validate(verbose=False), (mesh.name, 'invalid geometry'))


def profile(top, bottom, t, frame, fixed, station):
    """Bend the lining along the swept motion so it stays close to the skin."""
    axis = frame.translation
    across, up = -frame.col[1].xyz, frame.col[2].xyz
    a, b = top-axis, bottom-axis
    x, y = a.dot(across), a.dot(up)
    u, v = b.dot(across), b.dot(up)
    phi = atan2(x,y)*(1-t)+atan2(u,v)*t
    p = .25*t+.75*t**4.6
    radius = hypot(x, y)*(1-p)+hypot(u, v)*p
    radius += (-.0025-.004*max(0., 1.-4.*station) if fixed else .0003)*4*t*(1-t)
    q = (radius*sin(phi)-x)/(u-x)
    out = top.lerp(bottom, q)
    out.z += (radius*cos(phi)-(out-axis).dot(up))/up.z
    return out


def close_ends(bm, section, metal, bottom_index):
    """Triangulate in the local section plane, including the narrow inboard turn."""
    top, bottom = section[0].co, section[bottom_index].co
    along = (bottom-top).xy.normalized()
    pts = [Vector(((q.co-top).xy.dot(along), q.co.z-top.z)) for q in section]
    xy, _, triangles, source, _, _ = delaunay_2d_cdt(pts, [], [list(range(len(pts)))], 1, 1e-8)
    check(len(xy) == len(pts) and len(triangles) == len(pts)-2, 'end face')
    uv = bm.loops.layers.uv['UV_Base']
    for tri in triangles:
        poly = bm.faces.new([section[source[i][0]] for i in tri])
        poly.material_index = metal
        for l, i in zip(poly.loops, tri):
            l[uv].uv = (.15+xy[i].x, .65+xy[i].y)


def relief(bm, a, b, left, right, slots, uv, frame):
    """Shallow stepped recesses on the exposed face, as seen on LA-5018.

    Their location and inner colours are estimates. The small central glint
    is a face in a recess. No unseen mechanism is implied.
    """
    # Six recesses, three behind each of the middle and outer panels.
    panel = int(left)
    offset = round(left-panel, 3)
    if panel not in (1, 2) or offset not in (.174, .337, .667):
        return False
    centre = offset == .337
    mid = panel + {.174: .213, .337: .468, .667: .790}[offset]
    width = (.0215 if centre else .0128)*(1.065 if panel == 2 else 1.)
    margins = (left, mid-width-.002, mid-width, mid-width+.0035,
               mid+.14*width, mid+.42*width, mid+width-.0035, mid+width,
               mid+width+.002, right)
    check(all(q>p for p, q in zip(margins, margins[1:])), 'inset margin')
    depths = (0., 0., .0014, .008, .008, .008, .008, .0014, 0., 0.)
    rows = (3, 4, 5, 6, 7, 8, 9, 10, 11)
    across = (0., 0., .22, 1., 1., 1., 1., 0., 0.)
    cols = {}
    for i, x in enumerate(margins):
        span = (x-left)/(right-left)
        for j, d in zip(rows, across):
            if not i or i == len(margins)-1:
                vertex = (a if not i else b)[j]
            elif j in (rows[0], rows[-1]):
                continue
            else:
                pos = a[j].co.lerp(b[j].co, span)
                normal = pos-frame.translation
                axis = frame.col[0].xyz
                normal -= axis*axis.dot(normal)
                vertex = bm.verts.new(pos-normal.normalized()*depths[i]*d)
            cols[i,j] = vertex

    def patch(points, paint):
        face = bm.faces.new([cols[key] for key in points])
        face.material_index = slots[paint]
        face.smooth = paint == TREAD
        for loop, (x, t) in zip(face.loops, points):
            loop[uv].uv = margins[x]/3., RETURN[t]
        if paint != TREAD:
            for e in face.edges:
                e.smooth = False

    end = len(margins)-1
    for i in range(end):
        for j in rows[1:-2]:
            k = TREAD
            if 1 <= i <= 7:
                if j == 4 or i in (1, 7):
                    k = BACK
                elif j in (5, 9) or i in (2, 6):
                    k = LINE
                else:
                    k = 'M_TJ_Depth'
                    if centre and i == 4 and j == 7:
                        k = 'M_TJ_InsertMetal'
            patch([(i,j), (i+1,j), (i+1,j+1), (i,j+1)], k)
    # Blend the new columns into the unchanged rows above and below.
    for j, k in ((rows[0], rows[1]), (rows[-1], rows[-2])):
        pivot = min(range(end+1), key=lambda u:abs(margins[u]-(left+right)/2))
        tone = TREAD if j == rows[0] else BACK
        for i in range(end):
            patch([(0 if i < pivot else end, j), (i,k), (i+1,k)], tone)
        patch([(0,j), (pivot,k), (end,j)], tone)
    return True


def lining(bm, mesh, grid, stations, tracks, fixed, frame):
    """Complete the open shell through a swept cove and its two short end caps."""
    slots = {label: material_index(mesh, label) for label in (BACK, LINE, WALL)}
    if fixed:
        for k in (SEAL, TREAD, 'M_TJ_Depth', 'M_TJ_InsertMetal'):
            slots[k] = material_index(mesh, k)
    uv = bm.loops.layers.uv['UV_Base']
    rows = []
    for s in stations:
        upper, lower = grid[s, 1.], grid[s, -1.]
        row = [upper]
        for t in RETURN[1:-1]:
            p = profile(upper.co, lower.co, t, frame, fixed, s)
            row.append(bm.verts.new(p))
        rows.append(row+[lower])
    fixed_paint = (SEAL, LINE, TREAD, TREAD, TREAD, TREAD, TREAD, TREAD, TREAD, TREAD, BACK, LINE, SEAL)
    panel_paint = (LINE, BACK, BACK, BACK, WALL, WALL, WALL, WALL, WALL, WALL, BACK, BACK, LINE)
    paints = fixed_paint if fixed else panel_paint
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        inset = fixed and relief(bm, a, b, stations[i], stations[i+1], slots, uv, frame)
        for j, label in enumerate(paints):
            if inset and 3 <= j < 11:
                continue
            face = bm.faces.new([a[j], b[j], b[j+1], a[j+1]])
            face.material_index = slots[label]
            face.smooth = True
            for l, (h, k) in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                l[uv].uv = (stations[i+h]/3., RETURN[j+k])
        for j in (0, -1):
            bm.edges.get((a[j], b[j])).smooth = False
    for i in (0, -1):
        s = stations[i]
        boundary = [grid[s,t] for t in tracks[::-1]]
        section = boundary + rows[i][-2:0:-1]
        close_ends(bm, section, slots[LINE if fixed or s in (1., 2.) else BACK], len(tracks)-1)
        for a, b in zip(section, section[1:]+section[:1]):
            bm.edges.get((a, b)).smooth = False


def wing(scene, side):
    host = scene.objects['SM_TJ_Wing_'+side]
    mesh = host.data
    check(host.matrix_local.is_identity and len(mesh.uv_layers) == 8 and mesh.users == 1, 'host')
    check(host.active_material.name == 'M_TJ_V1_SkinWingPrint', 'object-linked print')
    src = bmesh.new()
    src.from_mesh(mesh)
    verts, faces = decode(src)
    stations = sorted({s for s, t in verts if 0 <= s <= 3})
    tracks = sorted({t for s, t in verts if -1 <= t <= 1})
    ctl, inv = control(scene, side, verts[0,1].co, verts[3,1].co)
    for index, panel in enumerate(PANELS):
        ss = [s for s in stations if index <= s <= index+1]
        name = 'SM_TJ_Slat'+panel+'_'+side
        data = bpy.data.meshes.new(name)
        data.materials.append(host.active_material)
        bm = bmesh.new()
        for k in src.loops.layers.uv.keys():
            bm.loops.layers.uv.new(k)
        layers = [(src.loops.layers.uv[k], bm.loops.layers.uv[k]) for k in src.loops.layers.uv.keys()]
        nodes = {}
        for s in ss:
            for t in tracks:
                v = verts[s,t].co.copy()
                # Trim both sides inside the old engraved crease. No scale keys.
                if s == ss[0] or s == ss[-1]:
                    n = ss[1] if s == ss[0] else ss[-2]
                    v = v.lerp(verts[n,t].co, .235 if s in (1., 2.) else .52)
                if abs(t) == 1:
                    v += (verts[s,.99*t].co-verts[s,t].co)*.58
                nodes[s,t] = bm.verts.new(v)
        for f, keys in faces.items():
            if all(index <= s <= index+1 for s,t in keys):
                q = bm.faces.new([nodes[key] for key in keys])
                q.smooth = True
                for old, new in zip(f.loops, q.loops):
                    for a, b in layers:
                        new[b].uv = old[a].uv
        check(len(bm.faces) == 240, 'skin transfer')
        lining(bm, data, nodes, ss, tracks, False, ctl.parent.matrix_basis)
        finish(bm, data)
        data.uv_layers.active_index = 0
        data.uv_layers[0].active_render = True
        obj = bpy.data.objects.new(name, data)
        host.users_collection[0].objects.link(obj)
        obj.parent = ctl
        obj.matrix_parent_inverse = inv
        obj['V94'] = 'Original V93 skin, lettering and rolled edge. Rigid moving panel.'
        if 'Base sheet' in host:
            obj['Base sheet'] = host['Base sheet']
    bmesh.ops.delete(src, geom=list(faces), context='FACES')
    # Retire the six old painted dots where the real rebates take over.
    # Preserve the V16 band mapping on the six moving skins and lower folds.
    band = src.loops.layers.uv[BAND]
    for face in src.faces:
        for loop in face.loops:
            u, v = loop[band].uv
            t = (v-.5)/.334
            if .34 < u < .96 and .9999 <= t <= 1.3551:
                loop[band].uv.y = .5+.334*(1.075+.28*(t-1.)/.355)
    lining(src, mesh, verts, stations, tracks, True, ctl.parent.matrix_basis)
    finish(src, mesh)
    # Real gaps and dark fixed lips replace all four superimposed strokes.
    for code in ('Joint1', 'Joint15', 'Break16', 'Break24'):
        ob = scene.objects['SM_TJ_Leading'+code+'_'+side]
        check(ob.type == 'CURVE' and not ob.children and not ob.animation_data, ob.name)
        bpy.data.objects.remove(ob, do_unlink=True)


CAMERAS = {
    'V94 • Wings': ((-.16, 0., 2.0), (.57, .95, .9), 15.5, 104, 14.0),
    'V94 • Left wing': ((-2.25, 2.55, 2.01), (.115, 1., .575), 7.68, 126, 2.),
    'V94 • Right wing': ((-2.25, -2.55, 2.01), (.115, -1., .575), 7.68, 126, -2.),
}


def views(scene):
    """Extra static inspection cameras only. Preserve the active pilot camera."""
    from mathutils import Quaternion

    group, = scene.objects['Review • cut camera'].users_collection
    for name, (centre, eye, width, lens, roll) in CAMERAS.items():
        data = bpy.data.cameras.new(name)
        data.sensor_fit, data.sensor_width, data.lens, data.clip_end = 'HORIZONTAL', 36, lens, 300
        camera = bpy.data.objects.new(name, data)
        group.objects.link(camera)
        camera.parent = scene.objects['TJ • Root']
        camera.location = Vector(centre)+Vector(eye).normalized()*(width*lens/36.)
        camera.rotation_mode = 'QUATERNION'
        camera.rotation_quaternion = (Vector(eye).to_track_quat('Z','Y') @
                                      Quaternion((0, 0, 1), radians(roll)))
        camera['V94'] = 'Inspection only. Omit this camera from the aircraft export.'
    note = bpy.data.texts.new('V94 • Moving slats')
    note.write("""V94 / Tejas Mk1 / leading-edge study
Select V94 • Left wing, V94 • Right wing or V94 • Wings as the active camera.
For the seated view, return to Review • Eye. All cameras are inspection aids.

349 closed   361 half   373 open   397 open   421 open   433 half   445 closed
Watch the rear edges change while the front sections hold at 373–421.
Deployment also appears around the departure and approach presentations.
CTRL_TJ_Slats_L and CTRL_TJ_Slats_R each carry three rigid panels.
The opening, timing, slots and sheen are illustrative. No game argument assigned.
""")
    for frame, caption in ((361, 'Slats   /   halfway out'), (409, 'Slats   /   hold'),
                           (433, 'Slats   /   halfway in')):
        scene.timeline_markers.new(caption, frame=frame)


def main():
    check(bpy.app.background and {'--factory-startup', '--disable-autoexec'} <= set(sys.argv)
          and not bpy.data.libraries, 'isolated background Blender only')
    src = Path(bpy.data.filepath)
    dst, = (Path(p).absolute() for p in sys.argv[sys.argv.index('--')+1:])
    for path in (src, dst):
        check(path == path.resolve() and path.is_relative_to(ROOT/'.research')
              and path.suffix == '.blend' and path.parent.is_dir(), path)
    check(not dst.exists() and not dst.is_symlink() and src.stat().st_nlink == 1, 'fresh copy')
    parent = ART/'Tejas-Mk1-V93.blend'
    check(digest(parent) == digest(src) == V93, 'exact V93 required')
    s = bpy.context.scene
    check(s.frame_current == 1 and s.frame_end == 673 and len(s.objects) == 776, 'V93 state')
    rub()
    for side in 'LR':
        wing(s, side)
    views(s)
    s['W94 revision'] = 'V94'
    s['W94 parent'] = V93
    s['W94 motion'] = 'Slats: 349 shut, 373–421 extended, 445 shut. Display poses only.'
    s.frame_set(1)
    bpy.context.view_layer.update()
    check(bpy.ops.wm.save_as_mainfile(filepath=str(dst), copy=True, relative_remap=False,
                                      compress=True) == {'FINISHED'}, 'save')
    check(digest(src) == digest(parent) == V93, 'parent changed')
    print('V94', dst.name, dst.stat().st_size, digest(dst), flush=True)


if __name__ == '__main__':
    main()
