"""Look at the moving crown to the right of the seat. Capture each requested
frame in a fresh Cycles session, including the fully open pause. No scene save.
"""
from pathlib import Path
import bpy,sys,math,json
root=Path.cwd()
sys.path[:0]=[str(root/'production/flight/motion'),str(root/'production/flight/cockpit')]
import views
views.LOOKS['turnUp']=(-33,24,102)
from bpy.app.handlers import persistent
shots={}
@persistent
def start(scene,*_):
    scene.render.use_persistent_data=False
@persistent
def finish(scene,*_):
    assert scene.camera.name=='Review • Eye' and not scene.render.use_persistent_data
    m=scene.objects['CTRL_TJ_Canopy']
    pane=scene.objects['SM_TJ_Canopy']
    assert pane.parent==m and pane.material_slots[0].material.name=='M_TJ_V18_MovingGlass'
    a=math.degrees(m.rotation_axis_angle[0])
    shots[Path(scene.render.filepath)]=(scene.frame_current,round(a,4))
bpy.app.handlers.render_init.append(start)
bpy.app.handlers.render_post.append(finish)
import capture as c
for path,(frame,angle) in shots.items():
    meta=path.with_suffix('.json')
    m=json.loads(meta.read_text())
    assert m['lens']=='turnUp' and m['image']==c.sha(path) and m['frame']==frame
    m.update(arc=c.sha(__file__),persistence=False,angles=views.LOOKS['turnUp'],open=angle)
    meta.write_text(json.dumps(m,indent=1)+'\n')
print('Reopened pane',len(shots))
