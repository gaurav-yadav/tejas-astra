"""Check all 193 visual samples against forward and return transforms on the V80 copy."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import Rig

src, dest = sys.argv[sys.argv.index("--")+1:]
poses = json.loads(Path(src).read_bytes())["poses"]
assert len(poses)==193
rig = Rig()
moving = {kid.name for parent in rig.objects.values() if parent.name != "TJ • Root"
          for kid in [parent,*parent.children_recursive] if kid.type == 'MESH'}
# Two authored diagonal links are constrained to moving brake targets
# instead of being parented to the plates. Check their return with the brakes.
links = set()
for side in ('L','R'):
    name = 'SM_TJ_AirBrakeDiagonal_'+side
    assert any(c.type=='STRETCH_TO' and c.target.name=='REF_TJ_AirBrakeSpot_'+side
               for c in bpy.data.objects[name].constraints)
    links.add(name)
moving.update(links)
anchors = {name:obj.matrix_world.copy() for name,obj in bpy.data.objects.items()
           if obj.type == 'MESH' and name not in moving and obj.parent and not obj.hide_render}
samples, checks = {}, 0
worst, fixed, reverse = 0., 0., 0.
first = {}
issues=set()
for i, item in enumerate(poses):
    state = item["state"]
    rig.apply(state)
    for name, matrix in anchors.items():
        now = bpy.data.objects[name].matrix_world
        delta = max(abs(now[r][c]-matrix[r][c]) for r in range(3) for c in range(4))
        fixed = max(fixed, delta)
        if delta>1e-5: issues.add(("fixed", name))
    for name in moving:
        o = bpy.data.objects[name]
        matrix = o.matrix_world.copy()
        if not i:
            first[name] = matrix
        if i:
            old = last[name]
            for corner in o.bound_box:
                v = Vector(corner)
                worst = max(worst, ((matrix @ v) - (old @ v)).length)
        if i==192:
            assert max(abs(matrix[r][c]-first[name][r][c]) for r in range(3) for c in range(4))<1e-5,name
        # Brake panels have distinct open and close tick counts. Compare
        # their return at matching fractions, independent of gear travel.
        if name not in samples:
            cursor = o
            while cursor and not cursor.name.startswith('SM_TJ_AirBrake_'):
                cursor = cursor.parent
            samples[name] = (cursor is not None or name in links, {})
        brake, data = samples[name]
        t = state['airbrakeTravel'] if brake else state['gearTravel']
        if i<=96:
            data[t] = matrix
        elif t in data:
            delta = max(abs(matrix[r][c]-data[t][r][c]) for r in range(3) for c in range(4))
            reverse = max(reverse,delta)
            if delta>1e-5: issues.add(("return", name))
            checks += 1
    last = {n:bpy.data.objects[n].matrix_world.copy() for n in moving}
assert reverse<1e-5 and fixed<1e-5 and len(anchors)>100 and checks>1000, (reverse, fixed, len(anchors),checks,sorted(issues)[:16])
report=dict(passed=True,samples=len(poses),movingMeshes=len(moving),fixedMeshes=len(anchors),
            returnComparisons=checks,maxReturnError=reverse,maxFixedError=fixed,
            largestCornerStep=worst,scope="Transform continuity and return only. No collision or clearance verdict.")
Path(dest).write_text(json.dumps(report,indent=2)+"\n")
print(report)
