"""Check the two overlapping rings of artwork on a guarded V80 session copy."""
import json
import sys
from pathlib import Path
from math import cos,sin,tau

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here),str(here.parent/'live3d')]
from rig import Rig, V80
from exterior import Rim

rig = Rig()
rim = Rim()
def tree(name):
    obj = bpy.data.objects["SM_TJ_"+name]
    return BVHTree.FromPolygons([obj.matrix_world @ v.co for v in obj.data.vertices],
                                [p.vertices[:] for p in obj.data.polygons])

def sample(level):
    rim.set(level)
    backing, skin = tree("RearRecess"), tree("RimFoldedLining")
    directions = [Vector((0,cos(tau*(j+.5)/360),sin(tau*(j+.5)/360))) for j in range(360)]
    mask = set()
    hits = 0
    for i in range(65):
        origin = Vector((-5.895-i*.01,0,1.99))
        for j, direction in enumerate(directions):
            liner = skin.ray_cast(origin, direction)[3]
            other = backing.ray_cast(origin, direction)[3]
            if liner is not None and other is not None:
                hits += 1
                if other<liner:
                    mask.add((i,j))
    assert hits > 20000, hits
    return mask,hits

base,_ = sample(0)
rows = []
for t in [i/10 for i in range(11)] + [i/10 for i in reversed(range(10))]:
    exposed,hits = sample(t)
    rows.append(dict(artBlend=t,bothHit=hits,visibleBacking=len(exposed),new=len(exposed-base)))
for mesh, rest, delta in rim.parts:
    data = np.empty_like(rest)
    mesh.vertices.foreach_get("co",data)
    assert np.array_equal(data,rest)
assert rows==rows[::-1]
report = dict(v80=V80, raysPerPose=65*360, restRestored=True, bothDirectionsMatch=True,
              comparison="Nearest artwork face on each radial ray where both surfaces are present", rows=rows)
(rig.path.parent/'liner.json').write_text(json.dumps(report,indent=2)+'\n')
print("Visible / new",[(r["visibleBacking"],r["new"]) for r in rows[:11]])
assert not any(r["new"] for r in rows), "Exposed artwork backing"
