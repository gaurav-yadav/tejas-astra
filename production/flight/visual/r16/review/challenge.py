"""During an actual render, the keyed actions replace transient Euler overrides.
For the coupled stress film remove only those two actions on the unsaved
process copy, before any shot. Confirm the evaluated transforms after every render.
"""
import bpy,sys,math,hashlib
from pathlib import Path
path=Path(__file__).with_name('edges.py')
assert hashlib.sha256(path.read_bytes()).hexdigest()=='763146d7f87cf0c8bf8160b90739bbbd137c2a2c2cc3f639021a0b683d04c357'
assert all(job.split(':')[0].endswith('+') for job in sys.argv[sys.argv.index('--')+4:])
s=bpy.context.scene
for side in 'LR':
    panel=s.objects['SM_TJ_AirBrake_'+side]
    assert panel.animation_data.action.name=='AN_TJ_AirBrake_'+side
    panel.animation_data_clear()
def verify_angles():
    for side in 'LR':
        ob=s.objects['SM_TJ_AirBrake_'+side]
        obj=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        assert not ob.animation_data and abs(math.degrees(obj.rotation_euler.x)-50)<.0001
        assert abs(math.degrees(obj.matrix_basis.to_euler().x)-50)<.0001
source=path.read_text()
anchor='bpy.ops.render.render(write_still=True)'
assert source.count(anchor)==1
exec(compile(source.replace(anchor,'verify_angles();'+anchor+';verify_angles()'),str(path),'exec'))
