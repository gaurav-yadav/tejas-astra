"""V4 inner main wheel relief. Mk1 0295 face, 0270/0286 lower outline.
Clocking, relief depth and mirrored far side are visual estimates.
"""
import bpy
from nose_leg import Relief, slab, turned


def _paint(label, rgb, metal, rough):
    mat = bpy.data.materials.new("M_TJ_V4_MainReturn_" + label)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.metallic = metal
    mat.roughness = rough
    inputs = mat.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = mat.diffuse_color
    inputs["Metallic"].default_value = metal
    inputs["Roughness"].default_value = rough
    return mat


def _relief(sign):
    part = Relief()
    x, z = -1.540, .6136
    shadow, graphite, paint, pipe = range(4)

    # Narrow dark step over the seam between the inner face and lip.
    turned(part, x, z, sign, [
        (1.069, .084, shadow), (1.056, .084, shadow),
        (1.056, .094, graphite), (1.060, .098, graphite),
        (1.069, .098, shadow),
    ], steps=32)
    part.boss(x, z, sign, [(1.056, .026), (1.050, .023), (1.048, .017)],
              [shadow, graphite], sides=16)

    # Two slightly inclined runs between the four painted pads in 0295.
    for direction in (1, -1):
        a = (x + direction*.062, sign*1.048, z + direction*.031)
        b = (x - direction*.031, sign*1.048, z + direction*.062)
        slab(part, a, b, .0085, .008, graphite, r=.003)
        for px, _, pz in (a, b):
            part.boss(px, pz, sign, [(1.062, .018), (1.052, .018),
                                     (1.042, .014), (1.039, .011)],
                      [shadow, graphite, paint], sides=10)
        part.sweep([a, (x + direction*.041, sign*1.036, z + direction*.038),
                    (x - direction*.010, sign*1.036, z + direction*.055), b],
                   [.0032]*4, pipe, sides=8)

    # Small exposed arcs under the cap, buried at both ends in the two rims.
    for offset in (-.015, .015):
        path = [(x + offset, sign*y, z - drop) for y, drop in (
            (1.090, .101), (1.099, .116), (1.112, .122),
            (1.133, .122), (1.148, .114), (1.153, .100))]
        part.sweep(path, [.003]*6, [graphite, pipe, pipe, pipe, graphite], sides=8)
    return part


def apply():
    scene = bpy.context.scene
    assert scene.frame_current == 1
    root = scene.objects["TJ • Root"]
    jobs = []
    for side, sign in (("L", 1), ("R", -1)):
        name = "SM_TJ_V4_MainReturn_" + side
        ctrl = scene.objects["CTRL_TJ_MainSupport_" + side]
        cap = scene.objects["SM_TJ_MainInnerCap_" + side]
        assert cap.parent == ctrl and name not in bpy.data.objects
        jobs.append((name, ctrl, cap.users_collection[0], sign))

    materials = [
        _paint("Recess", (.022, .026, .028), .28, .56),
        _paint("Graphite", (.065, .078, .081), .46, .47),
        _paint("Head", (.225, .248, .238), .22, .49),
        _paint("Tube", (.269, .279, .258), .58, .39),
    ]
    counts = {name: _relief(sign).attach(name, ctrl, root, collection, materials)
              for name, ctrl, collection, sign in jobs}
    return dict(added=list(counts), triangles=sum(counts.values()))
