"""Small rigid relief above the paired lamps, fitted on the all2 post.

The shallow arch and uneven returns follow f06406/08. The short highlight
in f01134 suggests a metal strap. Its folds and the hidden seats are provisional.
"""
import numpy as np

from links import Detail, unit


NAME = "SM_TJ_V1_NoseTrim"
POST = "SM_TJ_FrontPost"
FINISHES = ("M_TJ_V1_JointShadow", "M_TJ_V1_JointRim")


def geometry():
    # Frame 1, in the aircraft root. Lay out the relief relative to the
    # sloping post so that all three roots sit between NoseBand2 and 3.
    base = np.array([2.599, 0., 1.116])
    up = unit(np.array([-.113, 0., .654]))
    port = np.array([0., 1., 0.])
    axes = np.array([np.cross(port, up), port, up])
    detail = Detail()

    # Forward, port, up. Leave daylight under the longer starboard return.
    loop = np.array([
        (.041, -.048, .095), (.055, -.066, .097), (.064, -.083, .092),
        (.072, -.096, .080), (.078, -.105, .061), (.083, -.110, .037),
        (.090, -.111, .013), (.097, -.108, -.002), (.103, -.101, -.009),
        (.108, -.091, -.009), (.112, -.079, -.002), (.115, -.065, .013),
        (.117, -.046, .027), (.118, -.023, .035), (.118, .003, .038),
        (.118, .030, .038), (.116, .055, .034), (.113, .075, .025),
        (.107, .089, .012), (.099, .098, .006), (.089, .103, .010),
        (.079, .103, .026), (.070, .099, .055), (.061, .089, .079),
        (.050, .071, .087), (.039, .050, .088),
    ])
    detail.sweep(base + loop @ axes, [.0065] * len(loop), finish=0)

    # A single folded strap with clipped corners. The lower face enters the
    # dark arc and the back face is inside FrontPost, clear of the inner leg.
    section = np.array([
        (.008, .002), (.006, .004), (-.006, .004), (-.008, .002),
        (-.008, -.002), (-.006, -.004), (.006, -.004), (.008, -.002),
    ])
    rings = []
    for forward, height, angle in [
        (.060, .088, 0), (.093, .088, 0), (.105, .086, 24),
        (.114, .079, 53), (.118, .068, 82), (.118, .038, 90),
    ]:
        bend = np.radians(angle)
        normal = np.array([np.sin(bend), 0., np.cos(bend)])
        centre = np.array([forward, .016, height])
        ring = centre + section[:, :1] * port + section[:, 1:] * normal
        rings.append(base + ring @ axes)
    detail.loft(rings, finish=1)
    return detail


def apply():
    import bpy
    from mathutils import Vector

    scene = bpy.context.scene
    if scene.frame_current != 1 or scene.frame_subframe:
        raise ValueError("Fit the lamp trim at frame 1")
    if NAME in bpy.data.objects or NAME in bpy.data.meshes:
        raise ValueError("Nose trim already present")
    parent = scene.objects["CTRL_TJ_FrontSupport"]
    post = scene.objects[POST]
    collection = post.users_collection[0]
    finishes = [bpy.data.materials[name] for name in FINISHES]
    local = parent.matrix_world.inverted() @ scene.objects["TJ • Root"].matrix_world
    detail = geometry()
    vertices = [local @ Vector(point) for point in detail.vertices]
    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], [face for face, _, _ in detail.faces])
    for material in finishes:
        mesh.materials.append(material)
    for polygon, (_, slot, smooth) in zip(mesh.polygons, detail.faces):
        polygon.material_index = slot
        polygon.use_smooth = smooth
    mesh.update()
    obj = bpy.data.objects.new(NAME, mesh)
    obj.parent = parent
    collection.objects.link(obj)
    return dict(object=NAME, parent=parent.name, materials=list(FINISHES),
                triangles=sum(len(face) - 2 for face, _, _ in detail.faces),
                contacts={POST: ["both loop ends", "strap back"], NAME: ["strap to arc"]},
                source="f01134, f01502, f06406/08. Provisional depth and folds.")
