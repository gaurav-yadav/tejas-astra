"""Fixed underside, V1c. Photo f20533 viewed nose right, checked against f20532/35."""
from math import cos, sin, tau

import bmesh
import bpy
from mathutils.bvhtree import BVHTree


def remove_insets(old):
    # V1c includes forward art in the same mesh. Retire only the aft islands,
    # including the displaced fasteners and partially covered third triangle.
    bm = bmesh.new()
    try:
        bm.from_mesh(old.data)
        aft = [v for v in bm.verts if -4.7 < v.co.x < -2.424 and abs(v.co.y) < .67]
        if len(aft) != 954 or any(v.co.x > -2.55 or v.co.x < -3.16 for v in aft):
            raise ValueError("Expected V1c lower inset islands")
        bmesh.ops.delete(bm, geom=aft, context='VERTS')
        if len(bm.faces) != 10:
            raise ValueError("Unexpected forward art")
        bm.to_mesh(old.data)
        old.data.update()
    finally:
        bm.free()


def paint(label, rgb, roughness):
    mat = bpy.data.materials.new("M_TJ_V2_Belly_" + label)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = roughness
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = roughness
    return mat


class Relief:
    def __init__(self, body):
        mesh = body.data
        mesh.calc_loop_triangles()
        self.skin = BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],
                                         [t.vertices[:] for t in mesh.loop_triangles],
                                         all_triangles=True)
        self.points = []
        self.faces = []
        self.keys = []
        self.uv = []
        self.tile = -1

    def island(self, x, y):
        # One planar island per relief, with room to unfold the wedge skirts.
        self.origin = x, y
        self.tile += 1

    def point(self, x, y, height, scale=1):
        p, normal, _, _ = self.skin.ray_cast((x, y, .9), (0, 0, 1), 1)
        if p is None or normal.z > -.5 or not (-4.7 < x < -2.424 and abs(y) < .67):
            raise ValueError((x, y))
        self.points.append((x, y, p.z - height))
        u, v = self.origin
        self.uv.append(((self.tile % 4 + .5 + (x-u)*scale*1.8)/4,
                        (self.tile // 4 + .5 + (y-v)*scale*1.8)/4))
        return len(self.points) - 1

    def face(self, key, *indices):
        self.faces.append(indices)
        self.keys.append(key)

    def panel(self, centre, width):
        # Quiet narrow reveal and rolled edge. Follow the changing slope across
        # the belly rather than bridging the full width with a flat cap.
        def samples(lo, hi, count):
            return [lo, lo+.004] + [lo+.007+(hi-lo-.014)*i/count
                                    for i in range(count+1)] + [hi-.004, hi]

        self.island(-2.800, centre)
        xs = samples(-3.046, -2.554, 10)
        ys = samples(centre-width/2, centre+width/2, 8)
        rows = []
        for j, y in enumerate(ys):
            row = []
            for i, x in enumerate(xs):
                u, v = min(i, len(xs)-1-i), min(j, len(ys)-1-j)
                h = (-.0004, .0018, .0038)[min(u, v, 2)]
                chamfer = .0016 if u == v == 0 else 0
                row.append(self.point(x + (chamfer if i == 0 else -chamfer),
                                      y + (chamfer if j == 0 else -chamfer), h))
            rows.append(row)
        for j, (a, b) in enumerate(zip(rows, rows[1:])):
            for i in range(len(xs)-1):
                band = min(i, j, len(xs)-2-i, len(ys)-2-j)
                self.face(("Joint", "Edge", "Skin")[min(band, 2)],
                          a[i], b[i], b[i+1], a[i+1])

    def sweep(self, x, y, length, half_width, rise):
        # Split the wedge down the swept ridge. The brighter half falls away
        # to the panel and the dark half keeps a small visible rear lip.
        base = [(x, y-half_width), (x, y), (x, y+half_width),
                (x+length, y+.15*half_width)]
        self.island(x+length*.25, y)
        a, b, c, tip = [self.point(u, v, .0046 + rise*w)
                        for (u, v), w in zip(base, (.35, 1, .06, 0))]
        self.face("Slate", a, b, tip)
        self.face("Return", b, c, tip)
        foot = [self.point(u, v, .0026, 1.12) for u, v in base]
        top = [a, b, c, tip]
        for i in range(4):
            self.face("Throat", top[i-1], foot[i-1], foot[i], top[i])

    def stud(self, x, y, radius, cap):
        def ring(r, h):
            return [self.point(x+r*cos(i*tau/8), y+r*sin(i*tau/8), h) for i in range(8)]

        self.island(x, y)
        amber = cap == "Ochre"
        outer = ring(radius, .003)
        inner = ring(radius*.74, .012 if amber else .0053)
        centre = self.point(x, y, .014 if amber else .0053)
        for i in range(8):
            self.face("Joint", outer[i-1], inner[i-1], inner[i], outer[i])
            self.face(cap, inner[i-1], centre, inner[i])

    def bracket(self, sign):
        # Open toward the centreline on each side of the aft door corner.
        path = [(-2.501, .506), (-2.501, .579), (-2.431, .579), (-2.431, .506)]
        inset = [(-2.487, .506), (-2.487, .566), (-2.445, .566), (-2.445, .506)]
        self.island(-2.466, sign*.54)
        edge = [(self.point(x, sign*y, .0016), self.point(u, sign*v, .0016))
                for (x, y), (u, v) in zip(path, inset)]
        for (a, b), (c, d) in zip(edge, edge[1:]):
            indices = (a, c, d, b)
            self.face("Ochre", *(indices if sign > 0 else indices[::-1]))


def apply():
    scene = bpy.context.scene
    body = scene.objects["SM_TJ_Body"]
    old = scene.objects["SM_TJ_V1_LowerInsets"]
    name = "SM_TJ_V2_Belly_Rear"
    if (scene.frame_current != 1 or scene.frame_subframe or body.parent != old.parent
            or bpy.data.objects.get(name) or bpy.data.meshes.get(name)):
        raise ValueError("Expected frame 1 of V1c")
    art = Relief(body)
    for centre, width, ridge in [(-.315, .336, -.287), (.077, .246, .076)]:
        art.panel(centre, width)
        art.sweep(-2.968, ridge, .247, .055, .015)
        for x in (-2.982, -2.794, -2.581):
            art.stud(x, centre+width/2-.010, .0056, "Return")
    art.sweep(-2.813, -.367, .102, .027, .009)
    art.stud(-2.704, -.318, .023, "Ochre")
    for sign in (-1, 1):
        art.bracket(sign)

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(art.points, [], art.faces)
    palette = {
        "Skin": ((.159, .193, .220), .58),
        "Edge": ((.197, .230, .248), .49),
        "Joint": ((.059, .080, .096), .65),
        "Slate": ((.028, .041, .062), .55),
        "Return": ((.085, .109, .132), .54),
        "Throat": ((.016, .024, .035), .64),
        "Ochre": ((.72, .423, .065), .56),
    }
    for key, (rgb, roughness) in palette.items():
        mesh.materials.append(paint(key, rgb, roughness))
    uv = mesh.uv_layers.new(name="UV_Base")
    for face, key in zip(mesh.polygons, art.keys, strict=True):
        face.material_index = mesh.materials.find("M_TJ_V2_Belly_" + key)
        for i in face.loop_indices:
            uv.data[i].uv = art.uv[mesh.loops[i].vertex_index]
    mesh.update()
    if mesh.validate():
        raise ValueError(name)
    remove_insets(old)
    obj = bpy.data.objects.new(name, mesh)
    body.users_collection[0].objects.link(obj)
    obj.parent = body.parent
    obj.matrix_world = body.matrix_world.copy()
    obj.hide_render = obj.hide_viewport = False
    return dict(object=name, faces=len(art.faces), retired_faces=563,
                refs=["f20533", "f20532", "f20535"],
                limits="Provisional relief, small accents and bracket placement.")
