"""Fixed chin insert. Mk1 f20528/32/35 and V1c chin #36.

The split panel sets the scale. Sweep, depth and stud spacing are estimates.
Coordinates below are in TJ root space, with relief positive down.
"""
from math import cos, sin, tau


def _insert(skin):
    vertices, faces, slots = [], [], []

    def point(x, y, relief):
        # Keep the ring in the original packed skin clear of the insert.
        if x <= 1.942:x=1.951+(x-1.942)*.743
        vertices.append((x, y, skin(x, y) - relief))
        return len(vertices) - 1

    def face(indices, slot):
        faces.append(indices)
        slots.append(slot)

    def bridge(inner, outer, slot):
        for i in range(len(inner)):
            face((inner[i-1], inner[i], outer[i], outer[i-1]), slot)

    # Cross the host's centre crease and longitudinal station explicitly.
    # The outer two strips roll down to a narrow shadow against the skin.
    xs = (1.622, 1.624, 1.628, 1.640, 1.76569, 1.836, 1.936, 1.940, 1.942)
    ys = (.200, .198, .194, .102, .007, .003, 0, -.003, -.007,
          -.102, -.194, -.198, -.200)
    def height(x, y):
        edge = min(x-xs[0], xs[-1]-x, .200-abs(y))
        if edge < .005:
            return .0011 if edge < .001 else .0036
        return .0046 + .0016 * max(0, 1-abs(y)/.007)

    rows = [[point(x, y, height(x, y)) for x in xs] for y in ys]
    back = [[point(x, y, -.001) for x in xs] for y in ys]
    for j in range(len(ys)-1):
        a, b = rows[j:j+2]
        c, d = back[j:j+2]
        for i in range(len(xs)-1):
            strip = min(i, len(xs)-2-i, j, len(ys)-2-j)
            slot = 0
            if strip == 0:
                slot = 1
            elif strip == 1 or abs(ys[j] + ys[j+1]) < .009:
                slot = 2
            face((a[i], a[i+1], b[i+1], b[i]), slot)
            face((c[i], d[i], d[i+1], c[i+1]), 1)

    def rim(grid):
        return (grid[0] + [r[-1] for r in grid[1:-1]] + grid[-1][::-1]
                + [r[0] for r in grid[-2:0:-1]])

    bridge(rim(back), rim(rows), 1)

    # Narrow foot and swept, softly clipped end. Keep the tip off the skin.
    previous = None
    for aft, fore, width, depth in (
        (1.680, 1.906, .010, .003),
        (1.681, 1.905, .009, .011),
        (1.684, 1.900, .006, .016),
        (1.632, 1.778, .004, .120),
        (1.635, 1.771, .003, .124),
    ):
        ring = [point(aft, width, depth), point(fore, width, depth),
                point(fore, -width, depth), point(aft, -width, depth)]
        if previous is None:
            face(ring[::-1], 3)
        else:
            bridge(previous, ring, 3)
        previous = ring
    face(previous, 3)

    def spot(x, y, radius, height, slot):
        face(tuple(point(x + radius*cos(i*tau/8), y - radius*sin(i*tau/8), height)
                   for i in range(8)), slot)

    for side in (-1, 1):
        for i in range(6):
            spot(1.649+i*.053, side*.177, .005, .0055, 4)
        for i in range(5):
            y = side*(.033+i*.029)
            for x in (1.646, 1.918):
                spot(x, y, .0046, .0055, 4)
        for i in range(6):
            spot(1.694+i*.040, side*.024, .004, .0055, 4)
        spot(1.959, side*.188, .010, .001, 5)
        spot(1.957, side*.185, .0045, .0015, 6)
        # Faint paired dashes on the fixed strip beside the forward corners.
        x, y = 1.964, side*.157
        face(tuple(point(x+dx, y+dy, .0008) for dx, dy in
                   ((-.006,.002), (.006,.002), (.006,-.002), (-.006,-.002))), 1)
    return vertices, faces, slots


def _uv(mesh):
    # Separate face charts for the rolled lip and near-vertical blade sides.
    uv = mesh.uv_layers.new(name="UV_Chin")
    for poly in mesh.polygons:
        origin = mesh.vertices[poly.vertices[0]].co
        u = (mesh.vertices[poly.vertices[1]].co - origin).normalized()
        v = poly.normal.cross(u)
        coords = [(p.dot(u), p.dot(v)) for p in
                  (mesh.vertices[i].co - origin for i in poly.vertices)]
        left, bottom = map(min, zip(*coords))
        col, row = poly.index % 16, poly.index // 16
        for loop, (s, t) in zip(poly.loop_indices, coords):
            uv.data[loop].uv = ((col+.05+1.8*(s-left))/16, (row+.05+1.8*(t-bottom))/16)


def apply():
    import bpy
    from mathutils.bvhtree import BVHTree

    body = bpy.context.scene.objects["SM_TJ_Body"]
    root = body.parent
    name = "SM_TJ_V2_ChinPlate"
    if root.name != "TJ • Root" or bpy.data.objects.get(name):
        raise ValueError("Expected V1c fixed body and unused chin plate name")
    transform = root.matrix_world.inverted() @ body.matrix_world
    host = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    tree = BVHTree.FromPolygons([transform @ v.co for v in host.vertices],
                                [p.vertices[:] for p in host.polygons])

    def skin(x, y):
        hit, normal, _, _ = tree.ray_cast((x, y, 1.25), (0, 0, 1), .22)
        if hit is None or normal.z > -.9:
            raise ValueError(f"Missing fixed chin skin at {x}, {y}")
        return hit.z

    vertices, faces, slots = _insert(skin)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    _uv(mesh)
    for label, rgb, rough in (
        ("Slate", (.052, .075, .108), .51),
        ("Seam", (.035, .050, .066), .65),
        ("Roll", (.079, .106, .136), .39),
        ("Blade", (.019, .028, .046), .46),
        ("Stud", (.153, .180, .195), .38),
        ("Corner", (.44, .415, .292), .42),
        ("Glint", (.69, .660, .51), .33),
    ):
        mat = bpy.data.materials.new("M_TJ_V2_Chin" + label)
        mat.use_nodes = True
        mat.diffuse_color = (*rgb, 1)
        mat.roughness = rough
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = mat.diffuse_color
        shader.inputs["Roughness"].default_value = rough
        mesh.materials.append(mat)
    for poly, slot in zip(mesh.polygons, slots):
        poly.material_index = slot
    obj = bpy.data.objects.new(name, mesh)
    obj.parent = root
    body.users_collection[0].objects.link(obj)
    obj.hide_render = obj.hide_viewport = False
    return {"object": name, "parent": root.name, "faces": len(faces),
            "x": [min(x for x, _, _ in vertices), max(x for x, _, _ in vertices)]}
