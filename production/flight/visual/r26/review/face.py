"""Tight upper-right view aimed at the actual octagonal face.
Capture in the same studio as the wide shots. Check the projected
corners for every pose rather than assuming the screen stays in view.
"""
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import hashlib
shared=Path(__file__).with_name('see.py')
template=shared.read_text()
init=template.split('for k in jobs:')[0].replace("['panel:373']","['wheel:145']")
exec(compile(init,str(shared),'exec'))
r.resolution_x=c.width
r.resolution_y=c.width*9//16
for k in jobs:
    frame=dict(start=1,retract=289,landing=601,rest=673,face=373,dim=373)[k]
    s.frame_set(frame)
    illumination=light(k)
    s.camera=cam
    d=cam.data
    d.type='PERSP'
    d.sensor_fit='HORIZONTAL'
    d.sensor_width=36
    d.shift_x=d.shift_y=0.
    o=s.objects['SM_TJ_In_Standby_R']
    cap=o.data.polygons[31]
    assert len(cap.vertices)==8 and o.material_slots[cap.material_index].material.name=='M_TJ_Study15_right'
    points=[o.matrix_world@o.data.vertices[i].co for i in cap.vertices]
    centre=root.matrix_world.inverted()@(sum(points,Vector())/len(points))
    cam.location=(2.987,-.074,2.66)
    cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler()
    d.lens=18/math.tan(math.radians(10.5))
    bpy.context.view_layer.update()
    mat=root.matrix_world.inverted()@cam.matrix_world
    pts=[world_to_camera_view(s,cam,p)for p in points]
    assert all(.14<x<.86 and .14<y<.86 and z>0 for x,y,z in pts)
    file=out/f'{k}-{frame:04d}.png'
    r.filepath=str(file)
    bpy.ops.render.render(write_still=True)
    record=dict(source=c.info['sha256'],image=sha(file),lens=k,frame=frame,light=illumination,
        samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],projection=d.type,
        transform=[list(row) for row in mat],lens_mm=d.lens,shift=[0,0],span=None,
        capture=sha(__file__),shared=sha(shared),base=sha(c.__file__),eyes=sha(c.views.__file__),
        points=[[round(x*r.resolution_x,3),round((1-y)*r.resolution_y,3)] for x,y,z in pts])
    file.with_suffix('.json').write_text(json.dumps(record,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
