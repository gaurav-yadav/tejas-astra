"""Check a specific rear-frame sightline in the closed, saved aircraft.
Reopen parent and finish separately. No changes saved to either scene.
"""
from pathlib import Path
import bpy, sys, hashlib, json
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
root=Path.cwd()
sys.path.insert(0,str(root/'production/flight/cockpit'))
import views
out=root/'production/evidence/mac-visual-r01'
source=Path(bpy.data.filepath)
record=json.loads((out/'study.json').read_text())
before=source==root/record['direct_parent']
tag='r04' if before else 'v01'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=sha(source)
assert bpy.app.background and source==(root/record['direct_parent'] if before else out/record['file'])
assert digest==record['direct_parent_sha256' if before else 'sha256']
folder=out/'detail/closure'/tag
folder.mkdir(exist_ok=True,parents=True)
report=folder/'looks.json'
assert not report.exists()
tests=json.loads((out/'detail'/tag/'aft-day.json').read_text())
assert tests['sha256']==digest
s=bpy.context.scene
assert s.frame_current==1
cam=s.camera
assert cam.parent==s.objects['TJ • Root']
# Keep the original eye and its left/right offset tests. Reuse the existing
# rear gaze, the same light as the forward cockpit test and the full seat.
offsets=json.loads((out.parent/'mac-cockpit-r04/offsets/screen-check.json').read_text())
assert list(views.EYE)==offsets['eye_root']
assert offsets['sha256']==record['direct_parent_sha256']
base=json.loads((out/'v01/day-pilot.json').read_text())['photos']['pilot-day.png']['recipe']
assert s.world.name==base['world'] and s.view_settings.exposure==base['exposure']
s.world.node_tree.nodes['Background'].inputs[1].default_value=base['background']
bpy.data.collections[views.STAGE].hide_render=False
s.objects['Studio • matte sweep'].hide_render=True
for name,power in base['lamps'].items():s.objects[name].data.energy=power
assert base['window']==base['sun']==0
r=s.render
r.resolution_x,r.resolution_y=1728,972
r.resolution_percentage=100
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.use_persistent_data=True
r.use_motion_blur=False
r.film_transparent=False
s.cycles.samples=20
s.cycles.use_denoising=True
s.cycles.seed=5
s.cycles.use_animated_seed=False
s.cycles.adaptive_threshold=.025
root_matrix=cam.parent.matrix_world.copy()
batch=dict(source=source.name,sha256=digest,blender=bpy.app.version_string,script=sha(Path(__file__)),
   method='Aft-day rays projected to an approximate section at local X 2.203 near the rear frame. Each target is reprojected solely to locate the opening from the normal eye and r04 offsets. Confirm with first-hit rays through the actual pixel centres in each new render. Native pixels from top left. Eye, gaze, section and offset are art coordinates. No physical fit or in-game visibility established.',photos={})
def ray(matrix,w,h,f,x,y):
    return (matrix.to_3x3()@Vector(((x+.5-w/2.)/w*36/f,(h/2.-y-.5)/w*36/f,-1.))).normalized()
def visible(eye,d,clip):
    found,point,n,idx,obj,mat=s.ray_cast(graph,eye+d*clip,d,distance=900)
    return obj.name.removeprefix('SM_TJ_') if found else '-'
for side in ('R','L'):
    key='turn-'+side
    views.aim(cam,key)
    cfg=tests['photographs']['aft'+side+'-day.png']['recipe']
    w,h=cfg['resolution']
    m=Matrix(cfg['transform'])
    eye=m.translation
    for where in ('baseline','left' if side=='L' else 'right'):
        shifted=where!='baseline'
        delta=offsets['shots'][where]['delta_root']
        cam.location=Vector(views.EYE)+Vector(delta)
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        frame=cam.matrix_world.copy()
        samples=[]
        for u,v in [(778,60),(803,60),(816,60),(827,60),(850,60),(804,116),(793,161),(789,230)]:
            if side=='L':u=w-1-u
            d=ray(m,w,h,cfg['lens_mm'],u,v)
            local=root_matrix.inverted()@eye
            local_dir=root_matrix.inverted().to_3x3()@d
            target=eye+d*((2.203-local.x)/local_dir.x)
            proj=world_to_camera_view(s,cam,target)
            x,y=int(proj.x*r.resolution_x),int((1.-proj.y)*r.resolution_y)
            assert 0<=x<r.resolution_x and 0<=y<r.resolution_y and proj.z>0
            rd=ray(frame,r.resolution_x,r.resolution_y,cam.data.lens,x,y)
            samples.append(dict(macro_pixel=[u,v],macro_hit=visible(eye,d,cfg['clip_start']),
                       xy=[x,y],hit=visible(frame.translation,rd,cam.data.clip_start)))
        path=folder/(('offset' if shifted else 'centre')+side+'.png')
        assert not path.exists()
        recipe=dict(view=key,turn_deg=views.LOOKS[key],eye_root=list(cam.location),delta=delta,
               frame=s.frame_current,matrix=[list(a)for a in frame],lens_mm=cam.data.lens,clip=cam.data.clip_start,
               shift=[cam.data.shift_x,cam.data.shift_y],exposure=s.view_settings.exposure,resolution=[r.resolution_x,r.resolution_y],
               lights='v01/pilot-day',samples=s.cycles.samples,world=s.world.name)
        print('RAYS',path.name,[(a['xy'],a['hit'])for a in samples],flush=True)
        r.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        batch['photos'][path.name]=dict(sha256=sha(path),recipe=recipe,probes=samples)
        report.write_text(json.dumps(batch,indent=2,ensure_ascii=False)+'\n')
assert sha(source)==digest
