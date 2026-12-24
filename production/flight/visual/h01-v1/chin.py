"""H01-V1 lower nose paint. Local Mk1 f20532 (14:16.36), f20528,
f20535 and f17478. Sizes and tones are provisional. The existing lower
blade sits forward of the photo's central dark feature, so register the
pair against the closed leaf end and nose join with room for that blade.
"""
from math import cos, sin, tau


PREFIX = "SM_TJ_V1_Chin"
COLOURS = {
    "Pale": (.76, .765, .73),
    "Dot": (.018, .024, .032),
    "Witness": (.058, .075, .087),
}


def _pair():
    # Follow the keel crease with a shared centre edge. Small clipped
    # corners soften the silhouettes without giving the paint thickness.
    points, faces = [], []
    for x in (4.245, 4.755):
        start = len(points)
        for y, half in ((-.047, .037), (-.041, .043), (0, .043),
                        (.041, .043), (.047, .037)):
            points.extend(((x - half, y), (x + half, y)))
        for i in range(start, start + 8, 2):
            faces.append((i, i + 2, i + 3, i + 1))
    return points, faces, ["Pale"] * len(faces)


def _dots(side):
    # f20532: dark spots ~14 px from the aft edge of the 90 px split panel.
    points, faces = [], []
    for i in range(16):
        angle = -tau * i / 16
        points.append((2.541 + .016 * cos(angle), side * .130 + .016 * sin(angle)))
    points.append((2.541, side * .130))
    faces.extend((16, i, (i + 1) % 16) for i in range(16))

    def stroke(x, height, width, thickness):
        # Increasing |Y| goes up the parked panel on both sides.
        y = side * height
        dx, dy = width / 2, thickness / 2
        start = len(points)
        points.extend(((x - dx, y - dy), (x - dx, y + dy),
                       (x + dx, y + dy), (x + dx, y - dy)))
        faces.append(tuple(range(start, start + 4)))

    # f01134 resolves the upright ground symbol at the forward end.
    # f01502 / f01505 show a softer counterpart in the same position.
    # Join the stem and first bar in one outline, facing out on each side.
    start = len(points)
    for dx, height in ((-.013, .112), (-.013, .116), (-.002, .116),
                       (-.002, .131), (.002, .131), (.002, .116),
                       (.013, .116), (.013, .112)):
        points.append((2.756 + dx, side * height))
    outline = tuple(range(start, start + 8))
    faces.append(outline if side > 0 else outline[::-1])
    stroke(2.756, .105, .017, .0036)
    stroke(2.756, .097, .009, .0034)
    tones = ["Dot"] * len(faces)

    # Six low-coverage rows. Offsets run left to right as viewed from
    # outside either parked panel. Only the grouped contrast is depicted.
    rows = (
        (.142, ((0, 29), (37, 59), (66, 95))),
        (.129, ((0, 25), (31, 53), (62, 91), (99, 124), (130, 143))),
        (.116, ((59, 79), (87, 114), (121, 139))),
        (.101, ((0, 35), (42, 83), (90, 117), (124, 137))),
        (.088, ((0, 19), (28, 46), (54, 83), (91, 125))),
        (.075, ((0, 17), (30, 52), (58, 69), (77, 104))),
    )
    for height, spans in rows:
        for left, right in spans:
            centre = (left + right) * .0005
            stroke(2.650 + side * (.0715 - centre), height, (right - left) * .001, .0028)
            tones.append("Witness")
    return points, faces, tones


def _fit(host, artwork):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    # H01 stores both closed panel meshes and the body in aircraft root
    # coordinates before posing. Cast in that rest space even at frame 1.
    mesh = host.data
    skin = BVHTree.FromPolygons([v.co for v in mesh.vertices],
                                [tuple(p.vertices) for p in mesh.polygons])
    points, faces, tones = artwork
    vertices = []
    for x, y in points:
        hit, normal, index, _ = skin.ray_cast(Vector((x, y, 1.25)), Vector((0, 0, 1)), .3)
        if hit is None or normal.z > -.9 or mesh.polygons[index].material_index != 0:
            raise ValueError((host.name, x, y, "unexpected outer skin"))
        vertices.append((x, y, hit.z - .0004))
    return vertices, faces, tones


def _paint(key, rgb):
    import bpy

    material = bpy.data.materials.new("M_TJ_V1_Chin" + key)
    material.use_nodes = True
    material.diffuse_color = (*rgb, 1)
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = .49
    return material


def apply():
    import bpy

    scene = bpy.context.scene
    if scene.frame_current != 1 or scene.frame_subframe:
        raise ValueError("Chin artwork requires H01 frame 1")
    hosts = {"Pair": (scene.objects["SM_TJ_Body"], _pair())}
    for side, sign in (("L", 1), ("R", -1)):
        hosts["Dots_" + side] = (scene.objects["SM_TJ_FrontDoor_" + side], _dots(sign))
    for key in hosts:
        if PREFIX + key in bpy.data.objects or PREFIX + key in bpy.data.meshes:
            raise ValueError("Existing chin artwork: " + key)
    if any("M_TJ_V1_Chin" + key in bpy.data.materials for key in COLOURS):
        raise ValueError("Existing chin finishes")

    fitted = {key: _fit(host, art) for key, (host, art) in hosts.items()}
    paints = {key: _paint(key, rgb) for key, rgb in COLOURS.items()}
    notes = {}
    for key, (vertices, faces, tones) in fitted.items():
        host = hosts[key][0]
        mesh = bpy.data.meshes.new(PREFIX + key)
        mesh.from_pydata(vertices, [], faces)
        slots = list(dict.fromkeys(tones))
        for tone in slots:
            mesh.materials.append(paints[tone])
        for poly, tone in zip(mesh.polygons, tones):
            poly.material_index = slots.index(tone)
            poly.use_smooth = True
        mesh.update()
        obj = bpy.data.objects.new(PREFIX + key, mesh)
        # Identity child follows only its own surface through the whole pose.
        obj.parent = host
        host.users_collection[0].objects.link(obj)
        notes[obj.name] = dict(host=host.name, faces=len(faces), paint=slots)
    return notes
