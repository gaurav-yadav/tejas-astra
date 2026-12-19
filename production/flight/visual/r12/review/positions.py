"""Take coordinates from the actual saved painted assembly at the closed pose."""
from pathlib import Path
import hashlib, json
import bpy
import numpy as np

s=bpy.context.scene
src=Path(bpy.data.filepath)
assert bpy.app.background and s.frame_current == 1
doc=json.loads(src.with_name('study.json').read_text())
assert hashlib.sha256(src.read_bytes()).hexdigest() == doc['sha256']
dest=Path.cwd()/'.research/mac-visual-r12/fits'
dest.mkdir(parents=True,exist_ok=True)
dg=bpy.context.evaluated_depsgraph_get()
root=s.objects['TJ • Root']
ctrl=s.objects['CTRL_TJ_Canopy']
store={'axis':np.array(ctrl.rotation_axis_angle[1:]),'centre':np.array(ctrl.location)}
print('AXIS',ctrl.rotation_axis_angle[:],ctrl.location[:])
names=['Bow','BowSeal','Screen','ScreenToe','Canopy','AftFrame','AftFrameSeal',
       'CanopyArch','CanopyArchLiner','CanopyRail_L','CanopyRail_R','CanopyFlange_L','CanopyFlange_R',
       'Sill_L','Sill_R','In_SillLiner_L','In_SillLiner_R','SillPad0','SillPad1',
       'In_Visor_L','In_Visor_R','In_Visor_C','Spine','Shoulder_L','Shoulder_R']
for name in names:
    obj=s.objects.get('SM_TJ_'+name)
    if not obj:continue
    e=obj.evaluated_get(dg)
    mat=root.matrix_world.inverted()@e.matrix_world
    m=e.to_mesh()
    points=np.array([tuple(mat@v.co) for v in m.vertices])
    store[name]=points
    store[name+'-moving']=np.array(obj.parent==ctrl)
    store[name+'-edges']=np.array([e.vertices[:] for e in m.edges])
    print(name,'moves' if obj.parent==ctrl else 'fixed',len(points),points.min(axis=0).round(4),points.max(axis=0).round(4))
    e.to_mesh_clear()
np.savez_compressed(dest/(doc['revision']+'.npz'),**store)
