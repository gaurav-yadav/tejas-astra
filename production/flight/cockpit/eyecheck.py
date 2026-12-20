"""Check the r04 eye offsets and image hashes without saving the scene.

The default verifies the existing record. Only -- record creates missing evidence.
"""
from pathlib import Path
import bpy,sys,hashlib,json,collections
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
root=Path.cwd()
sys.path.insert(0,str(root/'production/flight/cockpit'))
import views
file=Path(bpy.data.filepath)
study=json.loads((file.parent/'study.json').read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert bpy.app.background and file.parent==root/'production/evidence/mac-cockpit-r04'
assert sha(file)==study['sha256']
s=bpy.context.scene
s.frame_set(1)
cam=s.camera
assert cam.name=='Review • Eye'
w,h=views.aim(cam,'forward')
s.render.resolution_x=1440
s.render.resolution_y=810
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False
s.render.use_motion_blur=False
s.render.use_persistent_data=True
s.cycles.samples=12
s.cycles.use_denoising=True
s.cycles.seed=5
s.cycles.use_animated_seed=False
folder=file.parent/'offsets'
report=folder/'screen-check.json'
record=sys.argv[-1]=='record' and '--' in sys.argv
if record:
    assert not report.exists()
    folder.mkdir(exist_ok=True)
else:
    assert report.is_file()
payload={'revision':file.parent.name,'sha256':study['sha256'],'eye_root':views.EYE,'yaw_pitch_hfov':views.LOOKS['forward'],'size':[1440,810],
    'method':'Four camera displacements chosen for this art review, with gaze fixed. Same geometry and original test data as the seated view. Values in model coordinates only. Each face is sampled at the centres of 21 rows and 21 columns. Classify a ray outside the camera bounds first, then report the first object hit inside the frame. An unobstructed sample cannot establish text legibility or validate an eye position on a real aircraft.',
    'shots':{}}
for key,dy,dz in [('baseline',0,0),('left',.055,0),('right',-.055,0),('higher',0,.028),('lower',0,-.028)]:
    cam.location=Vector(views.EYE)+Vector((0,dy,dz))
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    eye=cam.matrix_world.translation
    entry=dict(delta_root=(0,dy,dz),first_hits={})
    for face in ('left','right','centre'):
        o=s.objects['SM_TJ_In_Display_'+face]
        xyz=[o.matrix_world@v.co for v in o.data.vertices]
        hits=collections.Counter()
        for i in range(21):
            for j in range(21):
                a,b=(i+.5)/21,(j+.5)/21
                target=xyz[0].lerp(xyz[1],a).lerp(xyz[3].lerp(xyz[2],a),b)
                view=world_to_camera_view(s,cam,target)
                if view.z<=0 or min(view.x,view.y)<0 or max(view.x,view.y)>1:
                    hits['outside_frame']+=1
                    continue
                ok,_,_,_,obj,_=s.ray_cast(graph,eye,(target-eye).normalized(),distance=2)
                hits[obj.name if ok else 'none']+=1
        entry['first_hits'][o.name]=dict(hits)
    print(key,str(entry['first_hits']).replace('SM_TJ_In_',''),flush=True)
    if key!='baseline':
        dest=folder/(key+'.png')
        if record:
            assert not dest.exists()
            s.render.filepath=str(dest)
            bpy.ops.render.render(write_still=True)
        assert dest.is_file()
        entry['file']=dest.name
        entry['sha256']=sha(dest)
    else:
        assert entry['first_hits']==json.loads((file.parent/'reopen.json').read_text())['eye_to_face_grid_first_hits']
    payload['shots'][key]=entry
assert sha(file)==study['sha256']
if record:
    with report.open('x') as out:
        out.write(json.dumps(payload,indent=2)+'\n')
else:
    assert json.loads(report.read_text())==json.loads(json.dumps(payload))
    print('All five eye positions and four supplementary images match the saved evidence.')
