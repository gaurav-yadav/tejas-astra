"""H01-V1 cheek profile. Root-space art estimates from Aviation Wall 0045–47,
f01132 and f20532. Exterior-17/A also shows the starboard cheek on LA-5022.
"""
from math import asin, cos, sin, tau

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


PREFIX = "SM_TJ_V1_Cheek"
FINISHES = {
    # Linear colours. Separate solid finishes keep the packed skin intact.
    "Seat": ((.122, .164, .180), .53, .13),
    "Edge": ((.049, .067, .079), .54, .18),
    "Metal": ((.112, .133, .150), .34, .65),
    "Tick": ((.78, .418, .064), .57, .04),
    "Shade": ((.015, .024, .030), .66, .02),
}


def _profile(side, sample):
    """Sample the actual faceted shell, with +X forward and +Z up."""
    vertices, faces, finishes = [], [], []
    x0, z0 = 4.165, 1.956

    def row(points, height):
        loop = []
        for x, z in points:
            depth = sample(x, z) + height
            loop.append(len(vertices))
            vertices.append((x, side * depth, z))
        return loop

    def face(indices, finish):
        # CCW in XZ points toward -Y.
        faces.append(tuple(reversed(indices)) if side > 0 else tuple(indices))
        finishes.append(finish)

    def bridge(a, b, finish, ticks=False):
        for i in range(len(a)):
            key = "Tick" if ticks and i in (10, 17) else finish
            face((a[i-1], a[i], b[i], b[i-1]), key)

    def cap(loop, finish):
        for i in range(1, len(loop)-1):
            face((loop[0], loop[i], loop[i+1]), finish)

    # One continuous shell from buried seat through the small collar to the
    # blade. The second dark diagonal at 00:46 moves with the cast shadow.
    def circle(radius):
        # Two constant-width strokes painted directly into the seat faces.
        angles = [tau*i/24 for i in range(24)]
        half = asin(.003 / max(radius, .025))
        for index in (9, 16):
            angle = angles[index] + tau/48
            angles[index-1] += .055
            angles[index+2] -= .055
            angles[index:index+2] = [angle - half, angle + half]
        return [(x0 + radius*cos(a), z0 + radius*sin(a)) for a in angles]

    previous = row(circle(.061), -.0012)
    cap(previous[::-1], "Edge")
    for radius, height, finish in (
        (.061, .00115, "Edge"),
        (.058, .00130, "Edge"),
        (.055, .00135, "Seat"),
        (.036, .00135, "Seat"),
        (.025, .00135, "Seat"),
        (.016, .00135, "Seat"),
        (.014, .0024, "Edge"),
        (.011, .0036, "Metal"),
        (.010, .0090, "Metal"),
    ):
        current = row(circle(radius), height)
        bridge(previous, current, finish, ticks=radius in (.036, .025))
        previous = current

    # Use the centre tangent for the projecting part. Fitting its far edge
    # back onto the curved skin would twist the trailing point.
    centre = sample(x0, z0)
    for aft, width, half_thickness, height in (
        (.040, .050, .0042, .014),
        (.045, .055, .0033, .044),
        (.052, .054, .0025, .062),
        (.053, .052, .0016, .064),
    ):
        current = []
        for i in range(24):
            x = x0 - aft + width*cos(tau*i/24)
            z = z0 + half_thickness*sin(tau*i/24)
            current.append(len(vertices))
            vertices.append((x, side*(centre + height), z))
        bridge(previous, current, "Metal")
        previous = current
    cap(previous, "Metal")

    if side > 0:
        # Port only. A shaded lip suggests the triangular recess without
        # cutting the body. Keep clear of the hatch and existing yellow art.
        outline = [(4.173, 1.710), (4.184, 1.714), (4.228, 1.737),
                   (4.259, 1.744), (4.259, 1.748), (4.223, 1.753),
                   (4.184, 1.765), (4.173, 1.767)]
        outline = outline[2:] + outline[:2]
        bottom = row(outline, -.0014)
        rim = row(outline, .00125)
        inside = row([(4.198 + .82*(x-4.198), 1.741 + .82*(z-1.741))
                      for x, z in outline], .00062)
        # Fan from the broad aft edge across the shallow, pinched outline.
        cap([bottom[0]] + bottom[:0:-1], "Edge")
        bridge(bottom, rim, "Edge")
        bridge(rim, inside, "Seat")
        cap(inside, "Shade")

    return vertices, faces, finishes


def _finish(key):
    colour, roughness, metallic = FINISHES[key]
    mat = bpy.data.materials.new("M_TJ_V1_Cheek" + key)
    mat.use_nodes = True
    mat.diffuse_color = (*colour, 1)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return mat


def apply():
    scene = bpy.context.scene
    if scene.frame_current != 1 or scene.frame_subframe:
        raise ValueError("H01 cheek placement requires frame 1")
    root = scene.objects["TJ • Root"]
    body = scene.objects["SM_TJ_Body"]
    collection = scene.objects["SM_TJ_NoseTab_L"].users_collection[0]
    for name in (PREFIX+"_"+s for s in "LR"):
        if name in bpy.data.objects or name in bpy.data.meshes:
            raise ValueError("Existing cheek geometry: " + name)
    if any("M_TJ_V1_Cheek"+k in bpy.data.materials for k in FINISHES):
        raise ValueError("Existing cheek finishes")

    to_root = root.matrix_world.inverted() @ body.matrix_world
    skin = BVHTree.FromPolygons([to_root @ v.co for v in body.data.vertices],
                                [tuple(p.vertices) for p in body.data.polygons])
    builds = {}
    for label, sign in (("L", 1), ("R", -1)):
        def sample(x, z):
            point, normal, _, _ = skin.ray_cast(Vector((x, sign, z)),
                                                Vector((0, -sign, 0)), .7)
            if point is None or normal.y*sign < .7:
                raise ValueError((label, x, z, "unexpected body surface"))
            return point.y*sign

        builds[label] = _profile(sign, sample)

    materials = {key: _finish(key) for key in FINISHES}
    result = {}
    for label, (vertices, faces, finishes) in builds.items():
        name = PREFIX + "_" + label
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        slots = list(dict.fromkeys(finishes))
        for key in slots:
            mesh.materials.append(materials[key])
        for polygon, key in zip(mesh.polygons, finishes):
            polygon.material_index = slots.index(key)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj.parent = root
        collection.objects.link(obj)
        result[name] = dict(vertices=len(vertices), faces=len(faces),
                            ticks=2, lower_inset=label == "L")
    return result
