"""H01-V1 static rear housing, aircraft-root space (+Y port).

TJ • Root / 05 | Fin and rear body (collection of SM_TJ_FinBase):
    SM_TJ_FinBase retains the skin through CrownCapSeam and the common recess.
    SM_TJ_V1_ChuteClosed_{L,R} and SM_TJ_V1_ChuteOpen_{L,R} are siblings.
apply() installs the closed pair. For a transient comparison use set_open(True)
and restore set_open(False) before saving. No frame-dependent visibility.

Mk1-fZs1dI_lHNo/detail/f06824 at 04:44.618 gives a mouth about two thirds
of housing width, offset up, with a low dark shelf. f06769 and f06780 show
curved returns, a pale rectangle and olive lining. AW_00-41 and
AviationWall_0039_aft constrain the closed projection. f11281 and f15820
only support an alternate silhouette at distance. Depth, split width, hues
and the far-side lining are visual estimates. No deployment path is implied.
"""
from math import cos, sin, pi

PREFIX = "SM_TJ_V1_Chute"
PALETTE = {
    "Skin": ("687783", .48),
    "Edge": ("424c53", .56),
    "Shadow": ("11161b", .87),
    "Well": ("070a0d", .95),
    "Return": ("675f49", .64),
    "Liner": ("a69a44", .62),
    "Field": ("827e32", .68),
    "Tile": ("c9d3cc", .46),
}
FRONT = -6.385
CENTER = 2.694


def _mouth(section):
    """Continue H01's 40-point loop in its original order, then turn inward."""
    yield [(FRONT, y * .98, CENTER + (z - CENTER) * .98)
           for x, y, z in section], ["Edge"] * 40
    yield [(-6.381, y * .938, CENTER + (z - CENTER) * .938)
           for x, y, z in section], ["Return"] * 40
    # The lower shadow in f06824 has a straight brow below the circular lip.
    angles = [i * pi / 20 for i in range(40)]
    for x, radius, paint in [(-6.372, .103, "Edge"), (-6.375, .099, "Return"),
                             (-6.368, .095, "Shadow"), (-6.212, .092, "Well")]:
        loop = [(x, radius * cos(a), 2.707 + radius * sin(a)) for a in angles]
        colors = [paint] * 40
        if paint == "Edge":
            for i in range(26, 35):
                loop[i] = (-6.372, (i - 30) * .016, 2.598)
            colors[24:36] = ["Shadow"] * 12
        yield loop, colors


def _inset():
    """Follow the brow, then the curved lower sill in reverse, below the mouth."""
    for x, half_width, low, high, finish in (
        (-6.377, .055, 2.561, 2.595, "Shadow"),
        (-6.378, .050, 2.565, 2.590, "Skin"),
        (-6.365, .048, 2.567, 2.588, "Return"),
    ):
        middle = (low + high) / 2
        loop = [(x, i * half_width / 4, high) for i in range(-4, 5)]
        loop.append((x, half_width, middle))
        loop.extend((x, i * half_width / 3, low) for i in range(3, -4, -1))
        loop.append((x, -half_width, middle))
        yield loop, finish


def _leaf(section, side, opened):
    """Two concentric half shells with a narrow returned edge at the split."""
    # Use the actual asymmetric crown and keel. Trim the poles to short chords
    # so that both skins have finite edge widths at the ends of the split.
    rows = [(abs(section[i % 40][1]) * .98, section[i % 40][2]) for i in range(-9, 10)]
    for end, pole in [(0, section[30]), (-1, section[10])]:
        width, height = rows[end]
        tip = CENTER + .98 * (pole[2] - CENTER)
        chord = (width * .46, tip + .23 * (height - pole[2]))
        rows.insert(0 if end == 0 else len(rows), chord)
    angles = (0, 2, 6, 12, 19, 27, 35, 43, 45, 52, 59, 65, 70, 75, 80, 85, 90)
    cols = len(angles)
    count = cols * len(rows)
    vertices = []
    faces = []

    def panel(indices, color, smooth=False):
        faces.append((indices if side > 0 else indices[::-1], color, smooth))

    for inside in (False, True):
        for j, (width, height) in enumerate(rows):
            scale = 1 - .042 * inside
            z = CENTER + (height - CENTER) * (.98 - .038 * inside)
            for i, degrees in enumerate(angles):
                angle = degrees * pi / 180
                y = .0013 + (width * scale - .0013) * sin(angle)
                depth = .103 * width / rows[10][0] * scale * cos(angle)
                if opened:
                    # Outboard bulge, thin edge against the housing. Foreshorten
                    # the return to match the almost frontal view in f06824.
                    setback = .68 * (rows[10][0] - y)
                    point = (FRONT - setback, side * (.1475 + depth), z)
                    # A short folded return follows the rim on either side.
                    # The outer edge shares four positions with the housing.
                    if i == cols - 1 and 8 <= j <= 11:
                        rim_z = CENTER + (height - CENTER) * .98
                        point = (FRONT - .009 * inside, side * (width - .011 * inside), rim_z)
                else:
                    # Meet on the dark inner edge behind the visible split.
                    if inside and i == 0:
                        y = 0.
                    point = (FRONT - depth, side * y, z)
                a = len(vertices)
                vertices.append(point)
                if not i or not j:
                    continue
                quad = (a - cols - 1, a - cols, a, a - 1)
                if not inside:
                    panel(quad[::-1], "Skin", True)
                    continue
                color = "Shadow"
                if opened:
                    color = "Field"
                    if i in (1, 2, 10, 16) or j in (1, 6, 10, 11, 20):
                        color = "Liner"
                    if 5 <= i <= 9 and j in (7, 8):
                        color = "Tile"
                    if i == cols - 1 and 9 <= j <= 11:
                        color = "Return"
                panel(quad, color, True)

    # Walk the outside boundary once and bridge to the lining.
    border = list(range(cols))
    border.extend(range(2 * cols - 1, count, cols))
    border.extend(range(count - 2, count - cols - 1, -1))
    border.extend(range(count - 2 * cols, 0, -cols))
    for a, b in zip(border, border[1:] + border[:1]):
        panel((a, b, b + count, a + count), "Edge" if opened else "Shadow")
    return vertices, faces


def _material(bpy, key):
    name = "M_TJ_V1_Chute" + key
    color, roughness = PALETTE[key]
    mat = bpy.data.materials.new(name)
    rgb = [int(color[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgba = tuple(((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92
                 for v in rgb) + (1.,)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = roughness
    return mat


def _recess(base, section, materials, to_local):
    """Keep the original forward loops and UVs. Replace only the terminal dome."""
    import bmesh
    from mathutils import Vector

    mesh = base.data.copy()
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        vertices = list(bm.verts)
        previous = vertices[800:840]
        bmesh.ops.delete(bm, geom=vertices[840:], context="VERTS")
        slots = {}
        for key in ("Edge", "Return", "Shadow", "Well", "Skin"):
            slots[key] = len(mesh.materials)
            mesh.materials.append(materials[key])
        for ring, (loop, colors) in enumerate(_mouth(section)):
            current = [bm.verts.new(to_local @ Vector(p)) for p in loop]
            for i, color in enumerate(colors):
                if ring == 2 and 26 <= i < 34:
                    continue
                k = (i + 1) % len(loop)
                face = bm.faces.new((previous[i], current[i], current[k], previous[k]))
                face.material_index = slots[color]
                face.smooth = True
            if ring == 2:
                boundary = current[26:35] + previous[34:25:-1]
                for contour, finish in _inset():
                    inner = [bm.verts.new(to_local @ Vector(p)) for p in contour]
                    for i in range(len(inner)):
                        face = bm.faces.new((boundary[i-1], boundary[i], inner[i], inner[i-1]))
                        face.material_index = slots[finish]
                    boundary = inner
                bm.faces.new(boundary).material_index = slots["Well"]
            previous = current
        bm.faces.new(previous[::-1]).material_index = slots["Well"]
        bm.normal_update()
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    base.data = mesh


def _name(opened, side):
    return PREFIX + ("Open" if opened else "Closed") + ("_L" if side > 0 else "_R")


def set_open(enabled):
    """Static viewport/render override for the current scene."""
    import bpy

    for opened in (False, True):
        for side in (1, -1):
            obj = bpy.context.scene.objects[_name(opened, side)]
            obj.hide_render = obj.hide_viewport = opened != bool(enabled)
    return {"open": bool(enabled)}


def apply():
    import bpy
    from mathutils import Vector

    scene = bpy.context.scene
    if scene.frame_current != 1:
        raise ValueError("Apply the H01 cap at frame 1")
    base = scene.objects["SM_TJ_FinBase"]
    root = base.parent
    expected = [_name(opened, side) for opened in (False, True) for side in (1, -1)]
    if all(scene.objects.get(name) for name in expected):
        return set_open(False)
    if any(name in bpy.data.objects for name in expected):
        raise ValueError("Incomplete or conflicting H01 chute objects")
    if any("M_TJ_V1_Chute" + key in bpy.data.materials for key in PALETTE):
        raise ValueError("Conflicting H01 chute materials")
    if root is None or root.name != "TJ • Root" or len(base.data.vertices) != 1240 or base.data.shape_keys:
        raise ValueError("Expected H01 FinBase in root space")
    to_root = root.matrix_world.inverted() @ base.matrix_world
    section = [tuple(to_root @ base.data.vertices[i].co) for i in range(800, 840)]
    if any(abs(x + 6.38) > .00001 for x, y, z in section) or abs(section[0][1] - .1520925) > .00001:
        raise ValueError("Missing H01 perimeter at CrownCapSeam")
    materials = {key: _material(bpy, key) for key in PALETTE}
    _recess(base, section, materials, to_root.inverted())
    names = []
    for opened in (False, True):
        for side in (1, -1):
            name = _name(opened, side)
            vertices, panels = _leaf(section, side, opened)
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata([Vector(v) for v in vertices], [], [p for p, _, _ in panels])
            slots = {}
            for key in dict.fromkeys(color for _, color, _ in panels):
                slots[key] = len(mesh.materials)
                mesh.materials.append(materials[key])
            for polygon, (_, color, smooth) in zip(mesh.polygons, panels):
                polygon.material_index = slots[color]
                polygon.use_smooth = smooth
            mesh.update()
            obj = bpy.data.objects.new(name, mesh)
            obj.parent = root
            base.users_collection[0].objects.link(obj)
            names.append(name)
    return {**set_open(False), "leaves": names, "parent": root.name,
            "common": base.name, "source": "Mk1 f06824, f06769, AW_00-41",
            "provisional": "Static leaf curvature, recess depth and lining colours"}
