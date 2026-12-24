"""Optional H01-V1 still study. Root-local coordinates, +X towards the nose.

Mk1-fZs1dI_lHNo frames 0480–0481 show the crossed crown, quilted strips,
open corners and pale fan. 0670–0671 and 0675 give the other silhouette,
split strips and loose trailing threads. Counts, depth, twist and reach are
projected art estimates. The two shots have different folds and clocking.

The three meshes are siblings of FinBase. Install after tail.apply() at
frame 1. The caller selects the empty cap and the camera independently.
"""
from math import cos, pi, sin, tau


PREFIX = "SM_TJ_V1_Fabric"
PARTS = ("Canopy", "Fan", "Trail")
CROWN = (-16.84, 0.0, 2.875)
GATHER = (-9.91, 0.0, 2.757)
TILT = .405
VIEWS = {
    # photos.py order: target, outward direction, horizontal span, lens, aspect, frame, roll.
    "0481": ((-12.20, 0., 2.82), (-.75, -.66, -.014), 8.85, 420, 2.08, 1, 0),
    "0671": ((-12.12, 0., 2.82), (-.49, -.87, -.012), 11.3, 480, 2.36, 1, 0),
}
COLORS = {
    "Ivory": (.81, .782, .696),
    "Pearl": (.746, .744, .694),
    "Fold": (.54, .53, .474),
    "Stitch": (.185, .174, .151),
    "Braid": (.632, .487, .293),
    "Cord": (.73, .675, .555),
}


def _place(depth, across, up):
    # Single illustrative twist between the silhouettes in 0481 and 0671.
    return (CROWN[0] + depth, -across*cos(TILT) - up*sin(TILT),
            CROWN[2] + up*cos(TILT) - across*sin(TILT) - .017*depth)


def _canopy():
    """A continuous open sheet. Four strips share the edges of the crown."""
    vertices, faces, ends = [], [], []
    # Two closely spaced samples straddle each low, shaded seam.
    samples = (0., .034, .23, .50, .77, .966)
    stride = len(samples)
    axis = [(rib + t - 3) / 3 for rib in range(6) for t in samples] + [1.]
    last = len(axis) - 1
    mid = last // 2
    half = .77

    def puff(q):
        return abs(sin(3*pi*q)) ** .72

    def seam(index):
        return index % stride in (0, stride-1)

    def vertex(point):
        vertices.append(point)
        return len(vertices) - 1

    grid = []
    for j, v in enumerate(axis):
        row = []
        for i, u in enumerate(axis):
            depth = .132*(u*u + v*v) - .018*(puff(u) + puff(v))
            row.append(vertex(_place(depth, half*u, half*v)))
            if i and j:
                quad = (grid[-1][i-1], grid[-1][i], row[i], row[i-1])
                color = "Stitch" if seam(i-1) or seam(j-1) else "Ivory"
                faces.append((quad, color))
        grid.append(row)

    # Each edge runs in the same sense around the square. Winding continues
    # across the shared boundary, leaving real background between the lobes.
    edges = ([row[-1] for row in grid], grid[-1][::-1],
             [row[0] for row in reversed(grid)], grid[0])
    stations = (.045, .103, .16, .168, .24, .315, .323, .4, .47, .478,
                .55, .625, .633, .71, .79, .798, .87, .94, .987, 1.)
    for arm, edge in enumerate(edges):
        previous = edge
        for k, t in enumerate(stations):
            # Curved profile with a soft rolled shoulder and a narrowing lip.
            s = 1 - t
            depth = .132*s**3 + 3*.375*s*s*t + 3*1.16*s*t*t + 2.035*t**3
            radius = half*s**3 + 3*1.61*s*s*t + 3*1.885*s*t*t + 1.46*t**3
            width = half - .218*t - .025*sin(pi*t)
            split = 3 <= k <= 16
            gap = .036*sin(pi*(k-3)/13) if split else 0.
            row = []
            for i, q in enumerate(axis):
                if split and i == mid and k not in (3, 16):
                    row.append(None)
                    continue
                # The two halves separate briefly along their central valley.
                offset = width*q + gap*(1-abs(q))*(1 if q > 0 else -1)
                belly = puff(q) * (.048 + .015*sin(arm*2 + 7*t + 3*q))
                wave = .018*sin(5*t + arm*1.7 + q) + .009*cos(11*t + 4*q)
                r = radius + t*(wave - .081*q*q) + belly*sin(2.05*t)
                x = depth + .132*q*q*s*s - .018*puff(q)*s
                x += t*(.038*sin(arm*2.3 + 2*q) - .032*puff(q)*cos(2.1*t))
                u, v = ((r, offset), (-offset, r), (-r, -offset), (offset, -r))[arm]
                row.append(vertex(_place(x, u, v)))
            for i in range(last):
                if 4 <= k <= 16 and i in (mid-1, mid):
                    continue
                quad = (previous[i], row[i], row[i+1], previous[i+1])
                color = "Pearl" if (i//stride + arm) % 3 == 1 else "Ivory"
                if seam(i):
                    color = "Fold"
                if k in (3, 6, 9, 12, 15):
                    color = "Stitch" if k <= 6 else "Fold"
                faces.append((quad, color))
            previous = row
        ends.extend(vertices[index] for index in previous[::stride])
    return (vertices, faces), ends


def _strand(mesh, path, radii, color, sides=5):
    """Small round strokes along X-dominant paths with closed ends."""
    vertices, faces = mesh
    previous = []
    for (x, y, z), radius in zip(path, radii, strict=True):
        base = len(vertices)
        ring = list(range(base, base + (sides if radius else 1)))
        for i in range(len(ring)):
            angle = tau*i/sides
            vertices.append((x, y + radius*cos(angle), z + radius*sin(angle)))
        if previous:
            for i in range(sides):
                if len(previous) == 1:
                    face = (previous[0], ring[i], ring[i-1])
                elif len(ring) == 1:
                    face = (previous[i-1], previous[i], ring[0])
                else:
                    face = (previous[i-1], previous[i], ring[i], ring[i-1])
                faces.append((face, color))
        elif radius:
            faces.append((tuple(reversed(ring)), color))
        previous = ring
    if len(previous) > 1:
        faces.append((tuple(previous), color))


def _lines(ends):
    fan = ([], [])
    for n, (x, y, z) in enumerate(ends):
        path = []
        # Spread the tips across the end of the pale stroke. Point contacts
        # avoid a stack of coincident caps at the convergence and the cloth.
        for t in (0., .008, .31, .66, .92, 1.):
            bend = sin(pi*t)
            spread = 1 - .991*t
            path.append((x + t*(GATHER[0]-x),
                         y*spread + .007*bend*sin(n),
                         GATHER[2] + (z-GATHER[2])*spread - bend*(.011 + .004*cos(n))))
        _strand(fan, path, (0., .006, .0058, .005, .0038, 0.), "Braid")
    # A slender pale stroke runs into the middle of the existing dark recess.
    _strand(fan, (GATHER, (-9.57, .004, 2.751), (-8.71, -.004, 2.729),
                  (-7.58, .006, 2.712), (-7.31, .008, 2.693),
                  (-7.08, .003, 2.731), (-6.82, 0., 2.707),
                  (-6.23, 0., 2.707), (-6.212, 0., 2.707)),
            (.017, .013, .012, .012, .014, .015, .012, .012, 0.), "Cord", 8)
    trail = ([], [])
    for i in (-1, 0, 1):
        path = []
        for j in range(13):
            t = j / 12
            arc = sin(pi*t)
            path.append((CROWN[0] - 1.04*(1-t),
                         .104*(1-t) + arc*(.047*i + .042*cos(6*t)),
                         CROWN[2] - .32*(1-t) + arc*(.086*i - .105*sin(4*t))))
        _strand(trail, path, (0.,) + (.0055,)*11 + (0.,), "Cord")
    return fan, trail


def _shade(mat, key):
    mat.diffuse_color = (*COLORS[key], 1.)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(node for node in tree.nodes if node.type == 'BSDF_PRINCIPLED')
    shader.inputs["Roughness"].default_value = .84
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    if key in ("Ivory", "Pearl", "Fold"):
        # Keep the concave side readable in the large openings under backlight.
        shader.inputs["Sheen Weight"].default_value = .105
        diffuse = tree.nodes.new("ShaderNodeBsdfTranslucent")
        diffuse.location = (50, 410)
        diffuse.inputs["Color"].default_value = mat.diffuse_color
        mix = tree.nodes.new("ShaderNodeMixShader")
        mix.location = (365, 320)
        mix.inputs[0].default_value = .145
        output = next(node for node in tree.nodes if node.type == 'OUTPUT_MATERIAL')
        output.location = (600, 320)
        tree.links.new(shader.outputs[0], mix.inputs[1])
        tree.links.new(diffuse.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], output.inputs["Surface"])
    if key == "Ivory":
        # Two signed distances on the crown draw the X into the cloth itself.
        uv = tree.nodes.new("ShaderNodeTexCoord")
        uv.location = (-1050, 200)
        split = tree.nodes.new("ShaderNodeSeparateXYZ")
        split.location = (-850, 200)
        tree.links.new(uv.outputs["UV"], split.inputs[0])
        cross = tree.nodes.new("ShaderNodeMath")
        cross.operation = "MINIMUM"
        cross.location = (-440, 200)
        for i in range(2):
            distance = tree.nodes.new("ShaderNodeMath")
            distance.operation = "ABSOLUTE"
            distance.location = (-650, 250-180*i)
            tree.links.new(split.outputs[i], distance.inputs[0])
            tree.links.new(distance.outputs[0], cross.inputs[i])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.location = (-265, 200)
        dark, light = ramp.color_ramp.elements
        dark.position, light.position = .012, .018
        dark.color, light.color = (*COLORS["Stitch"], 1.), mat.diffuse_color
        tree.links.new(cross.outputs[0], ramp.inputs[0])
        tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])
        tree.links.new(ramp.outputs[0], diffuse.inputs["Color"])


def _populate(mesh, geometry, materials):
    vertices, faces = geometry
    mesh.from_pydata(vertices, [], [indices for indices, _ in faces])
    slots = {}
    for key in dict.fromkeys(color for _, color in faces):
        slots[key] = len(mesh.materials)
        mesh.materials.append(materials[key])
    for polygon, (_, color) in zip(mesh.polygons, faces):
        polygon.material_index = slots[color]
        polygon.use_smooth = len(polygon.vertices) == 4
    if mesh.name == PREFIX + "Canopy":
        uv = mesh.uv_layers.new(name="Cross")
        for loop in mesh.loops:
            x, y, z = vertices[loop.vertex_index]
            z += .017*(x - CROWN[0]) - CROWN[2]
            u = -y*cos(TILT) - z*sin(TILT)
            v = -y*sin(TILT) + z*cos(TILT)
            uv.data[loop.index].uv = (u+v, u-v)
    mesh.update()


def set_visible(enabled):
    """Toggle only this optional group in both viewport and render."""
    import bpy

    objects = [bpy.context.scene.objects[PREFIX + part] for part in PARTS]
    for obj in objects:
        obj.hide_viewport = obj.hide_render = not enabled
    return {"visible": bool(enabled)}


def apply():
    import bpy

    scene = bpy.context.scene
    if scene.frame_current != 1:
        raise ValueError("Install the static fabric study at frame 1")
    base = scene.objects["SM_TJ_FinBase"]
    if base.parent != scene.objects["TJ • Root"]:
        raise ValueError("Expected FinBase in H01 aircraft-root space")
    names = [PREFIX + part for part in PARTS]
    if not all(name in scene.objects for name in names):
        if any(name in bpy.data.objects or name in bpy.data.meshes for name in names):
            raise ValueError("Conflicting fabric mesh or partial installation")
        canopy, ends = _canopy()
        fan, trail = _lines(ends)
        materials, created = {}, []
        try:
            for key in COLORS:
                material = bpy.data.materials.new(PREFIX + "_" + key)
                created.append((bpy.data.materials, material))
                _shade(material, key)
                materials[key] = material
            for name, geometry in zip(names, (canopy, fan, trail), strict=True):
                mesh = bpy.data.meshes.new(name)
                created.append((bpy.data.meshes, mesh))
                _populate(mesh, geometry, materials)
                obj = bpy.data.objects.new(name, mesh)
                created.append((bpy.data.objects, obj))
                obj.parent = base.parent
                obj.hide_render = obj.hide_viewport = True
                base.users_collection[0].objects.link(obj)
        except Exception:
            # A failed install can be retried without leaving partial variants.
            for library, item in reversed(created):
                library.remove(item, do_unlink=True)
            raise
    triangles = sum(len(p.vertices)-2 for name in names for p in scene.objects[name].data.polygons)
    return {**set_visible(False), "meshes": names, "parent": base.parent.name,
            "collection": base.users_collection[0].name, "views": VIEWS,
            "triangles": triangles,
            "limits": "Static appearance from 0480, 0481 and 0671. Use with the empty cap. Projected proportions only."}
