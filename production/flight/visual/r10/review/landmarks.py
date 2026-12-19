"""Read the outer corners of the two panels from the selected file in static poses.
Run in background Blender on visual 10. The airframe and lighting remain fixed.
"""
from pathlib import Path
import bpy,json,math,hashlib
from mathutils import Vector
root=Path.cwd()
base=root/'production/evidence/mac-visual-r10'
file=Path(bpy.data.filepath)
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
doc=json.loads((base/'study.json').read_text())
assert bpy.app.background and file==base/doc['file'] and sha(file)==doc['sha256']
s=bpy.context.scene
assert s.frame_current==1
inv=s.objects['TJ • Root'].matrix_world.inverted()
def get(side):return s.objects['SM_TJ_AirBrake_'+side]
points={}
names=['rear_low','rear_high','front_low','front_high']
for angle in [0,24,50]:
    for side in 'RL':get(side).rotation_euler.x=math.radians(angle)
    bpy.context.view_layer.update()
    for side in 'RL':
        ob=get(side)
        corners={n:list(inv@ob.matrix_world@ob.data.vertices[i].co)for n,i in zip(names,[0,9,50,59])}
        if angle==0:
            for k,v in corners.items():
                assert abs(v[0]-(-5.008 if k.startswith('rear')else -4.270))<.000002 and (v[2]>2.44)==k.endswith('high')
        points.setdefault(str(angle),{})[side]=corners
        print(side,angle,tuple(round(q,3)for q in corners['rear_high']))
for side in 'RL':get(side).rotation_euler.x=0.
bpy.context.view_layer.update()
assert sha(file)==doc['sha256']
data=dict(sha256=doc['sha256'],script=sha(__file__),positions=points,
 note='Aircraft-local points on the selected artwork. The same rear inboard corner is used for each camera fit and each pose. No physical dimensions or angles follow from these landmarks.')
with (base/'brakes/landmarks.json').open('x')as stream:json.dump(data,stream,indent=1);stream.write('\n')
