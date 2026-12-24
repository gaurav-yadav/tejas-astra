"""Fixed exterior relief at the fin foot. Root coordinates at frame 1.

0100/0104 and LA5018 show the raised brow. 0296 and AW 00:41 resolve
the aft dark ends against the bright skins seen in 0841. Depth is artistic.
"""
from math import cos, sin, tau


FINISH = {
    # Linear colour, roughness, metallic
    "Brow": ((.157, .208, .230), .47, .14),
    "Roll": ((.236, .297, .313), .37, .30),
    "Flange": ((.399, .453, .451), .394, .44),
    "Shell": ((.663, .658, .613), .271, .699),
    "Turn": ((.612, .631, .601), .24, .79),
    "Seat": ((.067, .081, .086), .49, .38),
    "Inside": ((.019, .029, .034), .67, .06),
    "Deep": ((.004, .008, .011), .84, .0),
}


class Surface:
    def __init__(self, objects):
        from mathutils.bvhtree import BVHTree

        self.trees = []
        for obj in objects:
            local = obj.parent.matrix_world.inverted() @ obj.matrix_world
            self.trees.append(BVHTree.FromPolygons(
                [local @ v.co for v in obj.data.vertices],
                [tuple(p.vertices) for p in obj.data.polygons]))

    def side(self, x, z, sign):
        point = self.trees[0].ray_cast((x, sign, z), (0, -sign, 0))[0]
        if point is None:
            raise ValueError("Missing fin-base seat")
        return sign * point.y

    def crown(self, x, y):
        hits = [tree.ray_cast((x, y, 3.1), (0, 0, -1))[0] for tree in self.trees]
        return max(p.z for p in hits if p is not None)


class Loft:
    """One UV strip and two end islands per closed relief."""

    def __init__(self):
        self.points = []
        self.faces = []
        self.rows = 0

    def add(self, rings, bands, direction=1):
        start = len(self.points)
        n = len(rings[0])
        row = self.rows
        self.rows += 1
        for k, ring in enumerate(rings):
            self.points.extend(ring)
            if not k:
                continue
            base = start + (k - 1) * n
            v0, v1 = (row + .04 + .92 * i / len(bands) for i in (k-1, k))
            for i in range(n):
                a, b = base + i, base + (i+1) % n
                u, w = .02 + .66*i/n, .02 + .66*(i+1)/n
                face = (a, b, b+n, a+n)
                uv = ((u, v0), (w, v0), (w, v1), (u, v1))
                self.faces.append((face[::direction], bands[k-1], uv[::direction], True))
        for k, winding, u in ((0, -direction, .77), (len(bands), direction, .92)):
            ids = [start + k*n + i for i in range(n)]
            center = len(self.points)
            self.points.append(tuple(sum(axis)/n for axis in zip(*rings[k])))
            rim = [(u+.067*cos(tau*i/n), row+.5+.39*sin(tau*i/n)) for i in range(n)]
            for i in range(n):
                face = (center, ids[i-1], ids[i])
                uv = ((u, row+.5), rim[i-1], rim[i])
                self.faces.append((face[::winding], bands[k-1], uv[::winding], False))


def _brow(skin):
    # Rounded corners, nearly straight cheeks and a buried skirt. The last
    # rings turn back inside the front edge to a shallow dark stop.
    half = [(0, 1), (.46, 1), (.76, .99), (.89, .968), (.96, .92),
            (1, .84), (1.005, .66), (1.01, .39), (1.045, .19),
            (1.13, .055), (1.22, -.12), (.72, -.14), (0, -.14)]
    outline = half + [(-y, z) for y, z in half[-2:0:-1]]
    rings = []
    for index, (x, width, top) in enumerate([
            (-3.181, .107, 2.776), (-3.089, .098, 2.792),
            (-2.998, .089, 2.802), (-2.894, .078, 2.807),
            (-2.773, .070, 2.811), (-2.700, .067, 2.813),
            (-2.693, .066, 2.812), (-2.690, .064, 2.810),
            (-2.690, .061, 2.807), (-2.693, .059, 2.805),
            (-2.701, .058, 2.804), (-2.730, .056, 2.800),
            (-2.751, .054, 2.797)]):
        x -= .028
        ring = []
        for lateral, height in outline:
            if index >= 8 and height < 0:
                # Trim the inside sill short of the flared outer skirt.
                # That leaves a single continuous return around the mouth.
                lateral *= .784
                height = .021 if lateral else .027
            y = width * lateral * .818
            seat = skin.crown(x, y)
            if index == 0:
                # Keep the entire tail cap under the crest without inverting
                # the skirt where the crown climbs above the tapered roof.
                seat = min(seat, 2.754)
            above=top-seat
            ring.append((x, y, seat + height * (.8*above if above>0 else above)))
        rings.append(ring)
    art = Loft()
    art.add(rings, ["Brow"]*5 + ["Roll"]*4 + ["Inside"]*2 + ["Deep"], -1)
    return art


def _side(skin, sign):
    # AftInset is the thin curved backing, AftLip its small edge marks.
    # CrownReturn carries the entire closed tapered shell and its rolled end.
    plate, marks, shell = Loft(), Loft(), Loft()

    def point(x, offset, z):
        x = -3.889 + (x+3.889)*.944
        z = 2.657 + (z-2.657)*.916
        return x, sign * (skin.side(x, z, sign) + offset), z

    rings = []
    for x, height, lift in [
            (-3.433, .067, .001), (-3.436, .074, .003),
            (-3.444, .079, .0036), (-3.465, .080, .0036),
            (-3.551, .081, .0036), (-3.618, .082, .0036),
            (-3.709, .083, .0036), (-3.813, .084, .0036),
            (-3.836, .084, .0036), (-3.844, .080, .003),
            (-3.847, .073, .001)]:
        edge = [(lift, height*i/5) for i in range(-4, 5)]
        edge += [(lift-.0005, height-.002), (lift-.002, height),
                 (-.003, height), (-.003, -height),
                 (lift-.002, -height), (lift-.0005, -height+.002)]
        rings.append([point(x + .19*dz, off, 2.657+dz) for off, dz in edge])
    plate.add(rings, ["Seat"] + ["Flange"]*8 + ["Seat"], -sign)

    for row in (-1, 1):
        for i in range(8):
            dz = row * (.067 + .0006*i)
            x = -3.458 - .052*i + .19*dz
            dots = []
            for depth, radius in ((.0027, .0048), (.0039, .0048), (.0045, .0033)):
                dots.append([point(x+radius*sin(a), depth, 2.657+dz+radius*cos(a))
                             for a in (tau*j/8 for j in range(8))])
            marks.add(dots, ["Seat", "Shell"], sign)

    # Flattened inboard wall, full outer arc. The aft edge lifts away
    # from the backing and remains readable from the rear quarter.
    section = [(1, 0), (.965, .26), (.86, .51), (.70, .73), (.48, .90),
               (.26, .985), (.11, 1), (.03, .966), (0, .87), (0, .48),
               (0, 0), (0, -.48), (0, -.87), (.03, -.966), (.11, -1),
               (.26, -.985), (.48, -.90), (.70, -.73), (.86, -.51), (.965, -.26)]
    rings = []
    for x, inner, outer, height, rake in [
            (-3.465, -.004, .006, .019, .18),
            (-3.468, -.003, .008, .036, .18),
            (-3.476, -.003, .011, .046, .18),
            (-3.503, -.003, .015, .047, .17),
            (-3.572, -.003, .021, .049, .15),
            (-3.618, -.003, .029, .050, .12),
            (-3.698, -.003, .043, .052, .09),
            (-3.773, -.002, .054, .054, .06),
            (-3.825, .002, .060, .055, .04),
            (-3.863, .008, .062, .055, .02),
            (-3.884, .010, .062, .055, .00),
            (-3.888, .011, .061, .054, .00),
            (-3.890, .013, .059, .052, .00),
            (-3.889, .015, .056, .049, .00),
            (-3.885, .016, .055, .048, .00),
            (-3.864, .017, .053, .046, .00),
            (-3.839, .018, .051, .044, .00)]:
        rings.append([point(x+rake*height*v, inner+(outer-inner)*u, 2.657+height*v)
                      for u, v in section])
    shell.add(rings, ["Shell"]*10 + ["Turn"]*3 + ["Seat", "Inside", "Deep"], -sign)
    return {"AftInset": plate, "AftLip": marks, "CrownReturn": shell}


def _trim(obj,skin,sign):
    # The V1c outline crossed the new rolled face. Redraw the slim
    # contact shadow against the lower edge of the widened flange.
    d=obj.data
    assert d.users==1 and len(d.splines)==1 and len(d.splines[0].points)==8
    line=d.splines[0]
    line.points.add(14)
    d.bevel_depth=.0019
    d.bevel_resolution=1
    points=[(-3.432,.064),(-3.432,.032),(-3.432,0),(-3.432,-.032),(-3.432,-.060),
            (-3.433,-.069),(-3.436,-.075),(-3.442,-.079),(-3.452,-.081)]
    points+=[(-3.461-i*.0318,-.081-i*.0003)for i in range(13)]
    for vertex,(x,dz) in zip(line.points,points,strict=True):
        z=2.657+dz*.916
        x=-3.889+(x+.19*dz+3.889)*.944
        y=sign*(skin.side(x,z,sign)+.00035)
        vertex.co=(x,y,z,1.)
        vertex.radius=1.
    d.use_fill_caps=True


def _finish(label):
    import bpy

    rgb, rough, metal = FINISH[label]
    mat = bpy.data.materials.new("M_TJ_V6_Scoop_" + label)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.roughness, mat.metallic = rough, metal
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    return mat


def apply():
    import bpy
    from mathutils import Vector

    scene = bpy.context.scene
    root = scene.objects["TJ • Root"]
    base = scene.objects["SM_TJ_FinBase"]
    spine = scene.objects["SM_TJ_Spine"]
    name = "SM_TJ_V6_Scoop_Brow"
    if scene.frame_current != 1 or scene.frame_subframe or name in bpy.data.objects:
        raise ValueError("Expected a fresh exterior copy at frame 1")
    if base.parent != root or spine.parent != root:
        raise ValueError("Unexpected fixed body transforms")
    skin = Surface([base, spine])
    parts = {name: _brow(skin)}
    for side, sign in (("L", 1), ("R", -1)):
        _trim(scene.objects['SM_TJ_CrownTrim_'+side],skin,sign)
        for part, art in _side(skin, sign).items():
            key = "SM_TJ_" + part + "_" + side
            obj = scene.objects[key]
            mods = ["SOLIDIFY"] if part == "CrownReturn" else []
            if obj.parent != root or [m.type for m in obj.modifiers] != mods:
                raise ValueError(key)
            parts[key] = art

    palette = {key: _finish(key) for key in FINISH}
    counts = {}
    for key, art in parts.items():
        obj = scene.objects.get(key)
        points = art.points
        if obj:
            mesh=obj.data
            assert mesh.users==1 and mesh.name==key[6:]
            mesh.clear_geometry()
            mesh.materials.clear()
            local = obj.matrix_world.inverted() @ root.matrix_world
            points = [local @ Vector(p) for p in points]
        else:
            mesh=bpy.data.meshes.new(key)
        mesh.from_pydata(points, [], [f[0] for f in art.faces])
        labels = list(dict.fromkeys(f[1] for f in art.faces))
        for label in labels:
            mesh.materials.append(palette[label])
        layer = mesh.uv_layers.get("UV_Base") or mesh.uv_layers.new(name="UV_Base")
        for poly, (_, label, uv, smooth) in zip(mesh.polygons, art.faces):
            poly.material_index = labels.index(label)
            poly.use_smooth = smooth
            for loop, (u, v) in zip(poly.loop_indices, uv):
                layer.data[loop].uv = (u, v/art.rows)
        mesh.update()
        assert not mesh.validate()
        if obj:
            # V1c's open return used a thin Solidify. The new roll is closed.
            if obj.modifiers:
                obj.modifiers.remove(obj.modifiers[0])
        else:
            obj = bpy.data.objects.new(key, mesh)
            base.users_collection[0].objects.link(obj)
            obj.parent = root
        obj.hide_render = obj.hide_viewport = False
        counts[key] = len(mesh.loops) - 2*len(mesh.polygons)
    return {"trim":["CrownTrim_L","CrownTrim_R"], "triangles": counts, "added": name, "parent": root.name,
            "references": ["0100", "0104", "0296", "0841", "MoD-LA5018-first", "AW_00-41"],
            "provisional": "Crown width, recessed shading depth and flange dot spacing"}
