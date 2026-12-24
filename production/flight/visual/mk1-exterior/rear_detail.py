"""V5 exterior relief, frame 1. Artwork in the left brake axis basis.

f05347/50 for the broken glints, wall marks and fine curve. 0674 for
underside contrast, 0841 for the quiet closed face. Spacing and the
opposite well are provisional. Nothing bridges the moving boundary.
"""
from math import cos, radians, sin, tau

import numpy as np


# Linear RGB, roughness, metallic
FINISH = {
    "Cord": ((.022, .031, .034), .54, .12),
    "Band": ((.276, .295, .286), .33, .65),
    "Edge": ((.465, .479, .455), .30, .58),
    "Wash": ((.057, .079, .085), .58, .13),
    "Fold": ((.101, .135, .147), .55, .20),
    "Ridge": ((.159, .201, .213), .49, .24),
    "Paint": ((.198, .244, .263), .55, .11),
}


def _unit(v):
    return v / np.linalg.norm(v)


class Relief:
    """Closed ring strips with separate UV space for each strip and its caps."""

    def __init__(self):
        self.points = []
        self.faces = []
        self.rows = 0

    def strip(self, rings, tones, smooth=False, facets=()):
        start = len(self.points)
        count = len(rings[0])
        row = self.rows
        self.rows += 1
        for k, ring in enumerate(rings):
            base = len(self.points)
            self.points.extend(ring)
            if k == 0:
                continue
            for i in range(count):
                a, b = base + i, base + (i + 1) % count
                uv = [(.03 + .68 * u / count, row + .08 + .84 * v / len(tones))
                      for u, v in ((i, k-1), (i+1, k-1), (i+1, k), (i, k))]
                label = facets[i] if facets else tones[k-1]
                self.faces.append(((a-count, b-count, b, a), label, uv, smooth))
        for base, x, tone, step in ((start, .79, tones[0], -1), (base, .93, tones[-1], 1)):
            order = list(range(count))[::step]
            uv = [(x + .055*cos(tau*i/count), row + .5 + .33*sin(tau*i/count))
                  for i in order]
            self.faces.append(([base+i for i in order], tone, uv, False))

    def dot(self, point, normal, radius, tone, lift=.0012):
        normal = _unit(np.array(normal))
        u = _unit(np.cross(normal, [0, 1, 0]))
        v = np.cross(normal, u)
        rim = np.array([u*cos(i*tau/8) + v*sin(i*tau/8) for i in range(8)])
        self.strip([point + radius*rim - .00012*normal,
                    point + radius*.71*rim + lift*normal], [tone])


def _well():
    art = Relief()
    # Two short feet on the V1c flats. Keep the older black stroke visible
    # along the outboard edge. Vary width within a single continuous skin.
    path = np.array([
        (55, 394, -111.5, 6), (55, 394, -107, 6), (55, 394, -105, 4),
        (53, 397, -101, 3), (50, 404, -98, 3), (44, 416, -98, 3),
        (44, 437, -97, 3), (53, 469, -101, 3), (51, 486, -104, 3),
        (43, 519, -107, 3), (39, 537, -108, 3), (36, 557, -111, 3),
        (35, 590, -114, 3), (38, 609, -116, 3), (41, 618, -119, 3),
        (41, 621, -125, 4.5), (41, 621, -127, 5.5), (41, 621, -133.5, 5.5),
    ]) * .001
    tones = ["Band", "Edge", "Wash", "Band", "Band", "Edge", "Band", "Wash",
             "Cord", "Wash", "Band", "Cord", "Cord", "Cord", "Wash", "Edge", "Band"]
    rings = []
    for i, (x, y, z, radius) in enumerate(path):
        tangent = _unit(path[min(i+1, len(path)-1), :3] - path[max(i-1, 0), :3])
        u = _unit(np.cross(tangent, [1, 0, 0]))
        v = np.cross(tangent, u)
        rings.append([(x, y, z) + radius*(u*cos(j*tau/8) + v*sin(j*tau/8))
                      for j in range(8)])
    art.strip(rings, tones, smooth=True)

    # V1c pale side applique. Interrupted arcs sit below its painted dot row.
    for angle in (-36, -16, 4, 24, 41, 138, 155, 175, 196, 216):
        dy = .034 * cos(radians(angle))
        dz = .030 * sin(radians(angle))
        point = np.array([-.24932 - dy * .034 - dz * .49,
                          .55334 + dy, -.13630 + dz - .061*dy])
        art.dot(point, (1, .067, .49), .00255, "Ridge")
    for x, y, z in ((.073, .394, -.1115), (-.043, .394, -.1115),
                    (.064, .621, -.1335), (-.053, .621, -.1335)):
        art.dot(np.array([x, y, z]), (0, 0, 1), .004, "Band")
    return art


def _plate(vertices):
    art = Relief()
    # 0180 and 0242. Two dark stripes between the perforations read
    # against a rounded rim. Keep a glancing highlight on each return.
    def fold(centre,across,normal,width,height):
        return [centre + across*w*width + normal*h*height for w,h in
                ((-1.,-.08),(1.,-.08),(1.,.24),(.69,.83),
                 (.56,1.),(-.56,1.),(-.69,.83),(-1.,.24))]
    shades=("Wash","Wash","Wash","Ridge","Fold","Ridge","Wash","Wash")
    for col in (1, 7):
        rings=[]
        for row in (0, 10, 20, 30):
            index = row + col
            a,b,c,d=vertices[[index+60, index+61, index+71, index+70]]
            normal=_unit(np.cross(d-a,b-a))
            first=len(rings)
            for length in ((.164,.209,.985) if row==0 else
                           (.014,.718,.831) if row==30 else (.015,.985)):
                centre=(a+b)*.5*(1-length)+(d+c)*.5*length
                across=_unit((b-a)*(1-length)+(c-d)*length)
                end=len(rings)==0 or (row==30 and length>.8)
                rings.append(fold(centre,across,normal,.0084 if end else .0104,
                                  .0037 if end else .0093))
            for t in (.29,.81):
                r,s=rings[first+(row==0)],rings[-1-(row==30)]
                centre=(r[4]+r[5])*.5*(1-t)+(s[4]+s[5])*.5*t
                art.dot(centre,normal,.00245,"Wash",.00075)
            if row<30:
                a,b,c,d=vertices[[index,index+1,index+11,index+10]]
                outer=_unit(np.cross(b-a,d-a))
                art.dot((a+b)*.39+(c+d)*.11,outer,.0026,"Paint",.00036)
        art.strip(rings,["Wash"]*(len(rings)-1),facets=shades)
    # Trace the curved aft margin across the cast shadow.
    rings=[]
    for j in range(10):
        a,b=vertices[[j+60,j+70]]
        lo,hi=max(0,j-1),min(9,j+1)
        n=_unit(np.cross(b-a,vertices[60+hi]-vertices[60+lo]))
        centre=.913*a+.087*b
        if j in (0,9):
            other=1 if j==0 else 8
            centre=.912*centre+.088*(.913*vertices[60+other]+.087*vertices[70+other])
        rings.append(fold(centre,_unit(a-b),n,.0064,.0042))
    art.strip(rings,["Wash"]*9,facets=shades)
    return art


def _material(label):
    import bpy

    rgb, roughness, metallic = FINISH[label]
    mat = bpy.data.materials.new("M_TJ_V5_Brake" + label)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = roughness
    mat.metallic = metallic
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return mat


def apply():
    import bpy
    from mathutils import Matrix, Vector

    scene = bpy.context.scene
    if scene.frame_current != 1 or scene.frame_subframe:
        raise ValueError("Rear artwork requires eased plate at frame 1")
    objects = scene.objects
    root = objects["TJ • Root"].matrix_world
    basis = objects["REF_TJ_AirBrakeAxis_L"].matrix_world
    plate = objects["SM_TJ_AirBrake_L"]
    if len(plate.data.vertices) != 684:
        raise ValueError("Expected eased V5 brake plate topology")
    transform = basis.inverted() @ plate.matrix_world
    plate_art = _plate(np.array([tuple(transform @ v.co) for v in plate.data.vertices]))
    well_art = _well()
    additions = []
    for side, sign in (("L", 1), ("R", -1)):
        mirror = root @ Matrix.Diagonal((1, sign, 1, 1)) @ root.inverted()
        for part, art in (("Plate", plate_art), ("Well", well_art)):
            name = "SM_TJ_V5_Brake" + part + "_" + side
            if name in bpy.data.objects or name in bpy.data.meshes:
                raise ValueError(name)
            source = "SM_TJ_AirBrake_" if part == "Plate" else "SM_TJ_AirBrakeLining_"
            host = objects[source + side]
            parent = host if part == "Plate" else objects["REF_TJ_AirBrakeAxis_" + side]
            if part == "Well" and host.parent != parent:
                raise ValueError("Expected V1c fixed lining parent")
            local = parent.matrix_world.inverted() @ mirror @ basis
            additions.append((name, host, parent, local, art, sign))
    if any(m.name.startswith("M_TJ_V5_Brake") for m in bpy.data.materials):
        raise ValueError("Existing V5 brake palette")
    palette = {key: _material(key) for key in FINISH}
    created = {}
    for name, host, parent, local, art, sign in additions:
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([local @ Vector(p) for p in art.points], [],
                         [face[::sign] for face, _, _, _ in art.faces])
        labels = list(dict.fromkeys(f[1] for f in art.faces))
        for label in labels:
            mesh.materials.append(palette[label])
        layer = mesh.uv_layers.new(name="UV_Base")
        for polygon, (_, label, uv, smooth) in zip(mesh.polygons, art.faces):
            polygon.material_index = labels.index(label)
            polygon.use_smooth = smooth
            for loop, (u, v) in zip(polygon.loop_indices, uv[::sign]):
                layer.data[loop].uv = (u, v / art.rows)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        host.users_collection[0].objects.link(obj)
        obj.parent = parent
        obj.hide_viewport = obj.hide_render = False
        created[name] = {"parent": parent.name, "triangles": len(mesh.loops) - 2*len(mesh.polygons)}
    return {"objects": created, "materials": [m.name for m in palette.values()],
            "references": ["f05347", "f05350", "0674", "0841"],
            "provisional": "Well curve, mirrored accents and plate relief spacing"}
