"""Four additional views of the upper right surround, including two
lighting checks and a steep offset. Use temporary camera and lights only.
"""
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import sys
shared=Path('production/flight/visual/r26/review/see.py')
init=shared.read_text().split('for k in jobs:')[0].replace("['panel:373']","['wheel:145']")
exec(compile(init,str(shared),'exec'))
r.resolution_x=c.width
r.resolution_y=c.width*9//16
views={
    'rim':((2.974,-.114,2.596),(3.415,-.184,2.464),12.4,'day'),
    'shade':((2.974,-.114,2.596),(3.415,-.184,2.464),12.4,'dark'),
    'sun':((2.974,-.114,2.596),(3.415,-.184,2.464),12.4,'sweepL'),
    'turn':((3.105,-.027,2.562),(3.416,-.164,2.466),22.9,'day')}
for k in jobs:
    frame=373
    s.frame_set(frame)
    eye,focus,angle,cue=views[k]
    illumination=light(cue)
    s.camera=cam
    d=cam.data
    d.type='PERSP'
    d.sensor_fit='HORIZONTAL'
    d.sensor_width=36
    d.shift_x=d.shift_y=0.
    cam.location=eye
    cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler()
    d.lens=18/math.tan(math.radians(.5*angle))
    bpy.context.view_layer.update()
    mat=root.matrix_world.inverted()@cam.matrix_world
    ob=s.objects['SM_TJ_In_ShoulderKeys_R']
    points={}
    for i in (1,11,31,41):
        corners=[ob.matrix_world@ob.data.vertices[j].co for j in ob.data.polygons[i].vertices]
        pts=[world_to_camera_view(s,cam,p)for p in corners]
        points[i]=[[round(x*r.resolution_x,3),round((1-y)*r.resolution_y,3)] for x,y,z in pts]
        if i!=41:assert all(.03<x<.97 and .03<y<.97 and z>0 for x,y,z in pts)
    file=out/f'{k}-{frame:04d}.png'
    r.filepath=str(file)
    bpy.ops.render.render(write_still=True)
    record=dict(source=c.info['sha256'],image=sha(file),lens=k,frame=frame,light=illumination,
        samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],projection=d.type,
        transform=[list(row) for row in mat],lens_mm=d.lens,shift=[0,0],span=None,
        capture=sha(__file__),shared=sha(shared),base=sha(c.__file__),eyes=sha(c.views.__file__),points=points)
    file.with_suffix('.json').write_text(json.dumps(record,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
