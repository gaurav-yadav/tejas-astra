"""Frame-one polish after fabric.apply(). Fold weights are visual estimates
from the crossed cloth in 0481 and the softer, uneven shading in 0671.
"""
from math import pi, sin


def _cord(fan):
    # fabric._lines ends with eight octagonal rings and a single tip.
    # Leave the gather, both rings inside the recess and the tip in place.
    start = len(fan.vertices) - 65
    entry = fan.vertices[start].co.x
    end = fan.vertices[start + 6*8].co.x
    for ring in range(1, 6):
        first = start + 8*ring
        t = (fan.vertices[first].co.x - entry) / (end - entry)
        ease = t*t*(3 - 2*t)
        y = .005*sin(pi*t)**2
        z = 2.757 - .050*ease - .006*sin(pi*t)**2
        for side in range(8):
            vertex = fan.vertices[first + side]
            angle = side*pi/4
            radius = (.013, .012, .012, .014, .015)[ring-1]
            vertex.co.y = y + radius*sin(angle + pi/2)
            vertex.co.z = z + radius*sin(angle)


def _crown(canopy):
    # Match fabric._canopy's nonuniform seam samples. Rebuild only depth
    # from the original profile so a repeated pass cannot accumulate offsets.
    samples = (0., .034, .23, .50, .77, .966)
    axis = [(rib + t - 3)/3 for rib in range(6) for t in samples] + [1.]
    puff = [abs(sin(3*pi*q))**.72 for q in axis]
    for j, v in enumerate(axis):
        for i, u in enumerate(axis):
            if i in (0, 36) or j in (0, 36) or i == j == 18:
                continue
            fade = (1 - u*u)*(1 - v*v)
            roll = .012*sin(4*u + 2*v) + .008*sin(5*v - 3*u)
            fullness = .018 + fade*(.006*sin(5*u - v) + .004*sin(6*v + u))
            depth = .132*(u*u + v*v) - fullness*(puff[i] + puff[j])
            canopy.vertices[37*j + i].co.x = -16.84 + depth + fade*roll


def apply():
    import bpy

    scene = bpy.context.scene
    if scene.frame_current != 1:
        raise ValueError("H01-V1 drape requires frame 1")
    canopy = scene.objects["SM_TJ_V1_FabricCanopy"].data
    fan = scene.objects["SM_TJ_V1_FabricFan"].data
    # Four arms each omit twelve split samples. Each braid has 4 rings and 2 tips.
    if (len(canopy.vertices), len(fan.vertices)) != (1369 + 4*(20*37 - 12), 28*22 + 65):
        raise ValueError("Unexpected H01-V1 fabric layout")
    if any(mesh.users != 1 or mesh.is_editmode for mesh in (canopy, fan)):
        raise ValueError("Expected isolated fabric meshes in object mode")
    _cord(fan)
    _crown(canopy)
    fan.update()
    canopy.update()
    return {"frame": 1, "references": ["0481", "0671"], "cord_rings": 5,
            "crown": "Provisional asymmetric fold depths with fixed rim and center"}
