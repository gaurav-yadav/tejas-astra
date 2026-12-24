"""H01-V1 visual relief under the main covers. Call apply() on gear1 at frame 1.

The two unequal silhouettes and the fine dark outer arc follow the 04:27
and 04:30 crops. Depth and hidden joins are provisional. Each side is one
rigid mesh with seated, closed shells. All coordinates below are root-local.
"""
import numpy as np


def unit(v):
    return v / np.linalg.norm(v)


class Detail:
    def __init__(self):
        self.vertices = []
        self.faces = []

    def loft(self, rings, finish=0, smooth=False, bands=None):
        """Wind successive rings about their direction of travel."""
        previous = None
        for i, ring in enumerate(rings):
            current = tuple(range(len(self.vertices), len(self.vertices) + len(ring)))
            self.vertices.extend(ring)
            if previous is None:
                self.faces.append((current[::-1], finish, False))
            else:
                if bands:
                    finish, smooth = bands[i - 1]
                for j, index in enumerate(current):
                    quad = (previous[j - 1], previous[j], index, current[j - 1])
                    self.faces.append((quad, finish, smooth))
            previous = current
        self.faces.append((previous, finish, False))

    def eye(self, centre, width, axis, depth, scale):
        # Turn the rim back into a shallow recess. The centre stays below the lip.
        profile = [(.019, .033), (.029, .033), (.032, .030),
                   (.032, .020), (.029, .018), (.029, .013),
                   (.031, .011), (.031, .009)]
        theta = np.arange(24) * (np.pi / 12)
        circle = np.cos(theta[:, None])*width + np.sin(theta[:, None])*axis
        rings = [centre + scale * (circle * r + x*depth) for x, r in profile]
        self.loft(rings, bands=[(0, True), (1, True), (1, False), (2, True),
                                (2, False), (1, True), (2, True)])

    def diagonal(self, foot, seat, normal, scale):
        # Broad front, clipped shoulders and a slight flare at the cover.
        # Cut the last section on the inner lining slope, clear of the paint.
        centre = np.array(foot)
        axis = unit(np.subtract(seat, centre))
        inward = unit(normal)
        # Bend behind the visible silhouette before returning to the inset.
        # Splitting the turn keeps the small clipped corners from folding over.
        approach = unit(axis - inward)
        width = unit(np.cross(axis, [1, 0, 0]))
        depth = np.cross(width, axis)
        rings = []
        for point, half_width, half_depth, slope in [
            (centre - .038 * scale * axis, .014, .019, None),
            (centre - .030 * scale * axis, .030, .023, None),
            (centre - .012 * scale * axis, .040, .024, None),
            (centre + .018 * scale * axis, .040, .024, None),
            (centre + .059 * axis, .030, .020, None),
            (seat + .063 * inward - .065 * axis, .026, .018, axis - .65 * inward),
            (seat, .025, .014, inward),
        ]:
            w, h = half_width * scale, half_depth * scale
            b = .004 * scale
            section = [(h, w-b), (h-b, w), (b-h, w), (-h, w-b),
                       (-h, b-w), (b-h, -w), (h-b, -w), (h, b-w)]
            ring = np.array([x*depth + y*width for x, y in section])
            if slope is not None:
                offset = ring @ slope / np.dot(approach, slope)
                ring -= offset[:, None] * approach
            rings.append(point + ring)
        self.loft(rings)
        self.eye(centre, width, axis, depth, scale)

    def sweep(self, points, radii, finish, normal=None, start_axis=None):
        points = np.array(points)
        directions = [unit(b - a) for a, b in zip(points, points[1:])]
        across = np.array([0., 0., 1.])
        angles = np.arange(12)[:, None] * (np.pi / 6)
        rings = []
        for i, (point, radius) in enumerate(zip(points, radii)):
            axis = unit(directions[max(i-1, 0)] + directions[min(i, len(directions)-1)])
            if i == 0 and start_axis is not None:
                axis = np.array(start_axis)
            vertical = unit(np.cross(axis, across))
            across = np.cross(vertical, axis)
            rings.append(point + radius * (np.cos(angles)*across + np.sin(angles)*vertical))
        if normal is not None:
            offset = (points[-1] - rings[-1]) @ normal / np.dot(axis, normal)
            rings[-1] += offset[:, None] * axis
        self.loft(rings, finish, smooth=True)


def geometry():
    detail = Detail()
    # Local slopes sampled on gear1's inner lining, checked seated in gear337.
    lower = (-1.348, .981, .626)
    upper = (-1.177, 1.109, .787)
    # The inner face turns near the last two corners. Keep the end cap just
    # inside this lining instead of approaching the far wall of the inset.
    detail.diagonal(lower, (-1.06089, .81271, .98538), (-.637, .587, .572), .83)
    detail.diagonal(upper, (-.98133, .90445, 1.01239), (-.802, .462, .619), .93)
    # Hide the small end face entirely within the existing inner lip.
    detail.sweep([(-1.439, 1.097, .614), (-1.420, 1.064, .621),
                  (-1.369, 1.008, .622), lower], [.013, .024, .024, .020], 0,
                 start_axis=(1., 0., 0.))
    # A single bowed edge, leaving the light gap beside the sloping face.
    detail.sweep([upper, (-1.172, 1.149, .829), (-1.147, 1.170, .867),
                  (-1.111, 1.166, .907), (-1.042, 1.125, .968),
                  (-.968, 1.058, 1.020), (-.89095, .96878, 1.07405)],
                 [.009, .008, .007, .007, .007, .008, .010], 2, (-.910, .346, .700))
    return detail


def apply():
    import bpy
    from mathutils import Vector

    scene = bpy.context.scene
    if scene.frame_current != 1 or scene.frame_subframe:
        raise ValueError("Fit V1 joints at frame 1")
    detail = geometry()
    root = scene.objects["SM_TJ_Body"].parent
    names = ["SM_TJ_V1_Joint_" + side for side in "LR"]
    if any(name in bpy.data.objects or name in bpy.data.meshes for name in names):
        raise ValueError("V1 joints already present")

    finishes = []
    for suffix, colour, roughness in (
        ("Cast", (.088, .104, .111), .48),
        ("Rim", (.173, .193, .200), .39),
        ("Shadow", (.028, .035, .039), .55),
    ):
        mat = bpy.data.materials.new("M_TJ_V1_Joint" + suffix)
        mat.use_nodes = True
        mat.diffuse_color = (*colour, 1.)
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = mat.diffuse_color
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = .24
        finishes.append(mat)

    for name, sign in zip(names, (1, -1)):
        side = name[-1]
        parent = scene.objects["CTRL_TJ_MainSupport_" + side]
        collection = scene.objects["SM_TJ_Axle_" + side].users_collection[0]
        local = parent.matrix_world.inverted() @ root.matrix_world
        vertices = [local @ Vector((x, sign*y, z)) for x, y, z in detail.vertices]
        faces = [face if sign > 0 else face[::-1] for face, _, _ in detail.faces]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        for mat in finishes:
            mesh.materials.append(mat)
        for poly, (_, slot, smooth) in zip(mesh.polygons, detail.faces):
            poly.material_index = slot
            poly.use_smooth = smooth
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj.parent = parent
        collection.objects.link(obj)
    return dict(objects=names, materials=[mat.name for mat in finishes],
                triangles_per_side=sum(len(f)-2 for f, _, _ in detail.faces),
                source="Mk1 04:27 and 04:30, gear1. Provisional hidden depth.")
