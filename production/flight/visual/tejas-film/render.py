"""Render a selected range from the single approved packed file.
Run from project root with Blender background mode. See README for examples.
"""
import bpy,sys,os,time,re,json
from pathlib import Path
from mathutils import Matrix
from argparse import ArgumentParser

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'hardware-h01')]
from cut import AIRCRAFT,SHOTS,INSIDE,UP,WIDTH,HEIGHT
from hardware import scene as sc,root,sha
from light import Stage
from lenses import move

def parse():
    p=ArgumentParser()
    p.add_argument('folder')
    p.add_argument('width',type=int)
    p.add_argument('samples',type=int)
    p.add_argument('frames',nargs='+',help='Name, all, 400, 400-460 or shot@5')
    p.add_argument('--cycles-device',default='CPU')
    p.add_argument('--draft',action='store_true')
    p.add_argument('--again',action='store_true')
    opts=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert re.fullmatch('[a-z0-9-]+',opts.folder)
    assert 128<=opts.width<=4096 and 1<=opts.samples<=1024
    return opts

def selection(args):
    request=set()
    names={s.name:s for s in SHOTS}
    for token in args:
        sel,at,n=token.partition('@')
        if sel=='all' or sel in names:
            for shot in (SHOTS if sel=='all' else (names[sel],)):
                if at:
                    request.update(shot.start+round((shot.count-1)*i/max(1,int(n)-1)) for i in range(int(n)))
                else:
                    request.update(range(shot.start,shot.stop))
        else:
            start,sep,end=sel.partition('-')
            request.update(range(int(start),int(end or start)+1))
    assert request and min(request)>=0 and max(request)<SHOTS[-1].stop
    return request

args=parse()
source=Path(bpy.data.filepath).resolve()
project=Path.cwd().resolve()
assert bpy.app.background and source==project/'Tejas-Mk1.blend'
assert sha(source)==AIRCRAFT and len(bpy.data.actions)==32
assert (sc.frame_start,sc.frame_end,sc.frame_current)==(1,673,1)
# A linked checkout may use its containing repository's ignored frame directory.
home=Path(os.environ.get('TEJAS_FILM_ROOT',project)).resolve()
assert project==home or project.is_relative_to(home/'.research')
base=home/'.research/tejas-film'
dest=base/args.folder
dest.mkdir(parents=True,exist_ok=True)
assert dest.resolve().is_relative_to(base.resolve())
frames=selection(args.frames)
r=sc.render
r.resolution_percentage=100
r.resolution_x=args.width
r.resolution_y=round(args.width*HEIGHT/WIDTH)
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8' if args.draft else '16'
r.image_settings.compression=23
r.use_stamp=r.film_transparent=False
r.use_motion_blur=not args.draft
r.motion_blur_shutter=.44
r.use_persistent_data=True
cc=sc.cycles
cc.device='CPU' if args.cycles_device=='CPU' else 'GPU'
cc.use_denoising=True
cc.use_adaptive_sampling=True
cc.adaptive_threshold=.024 if args.samples>=24 else .041
cc.adaptive_min_samples=min(8,args.samples)
cc.samples=args.samples
cc.use_animated_seed=False
cc.seed=31
cc.max_bounces=6
cc.diffuse_bounces=2
cc.glossy_bounces=3
cc.transparent_max_bounces=10
cc.sample_clamp_indirect=4
sc.render.fps=24

def make(name,data=None):
    ob=bpy.data.objects.new(name,data)
    sc.collection.objects.link(ob)
    ob.rotation_mode='QUATERNION'
    return ob

def curves(action):
    return [c for layer in action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]

# Snapshot source times including Bezier handles. Each cut gets a fresh affine
# map so opening, wheel travel and screen sheet selection keep their own curves.
channels=[]
for a in bpy.data.actions:
    if not a.name.startswith('AN_TJ_'):
        continue
    for c in curves(a):
        channels.append((a,c,[(p.co.x,p.handle_left.x,p.handle_right.x)for p in c.keyframe_points]))
settle=curves(root.animation_data.action)[0]
def retime(shot):
    for a,c,points in channels:
        a0,a1=shot.first,shot.last
        if shot.name=='horizon' and 'Study' in a.name:
            a0,a1=345.,429.
        if shot.name=='eye' and 'Study' in a.name:
            a0,a1=429.,673.
        if shot.name=='settle' and 'AirBrake' in a.name:
            a0,a1=570.,577.
        if shot.name=='brakes' and 'AirBrake' in a.name:
            a0,a1=574.,620.
        if shot.name=='home' and 'Canopy' in a.name:
            a0,a1=9.,91.
        factor=(shot.count-1)/(a1-a0)
        for pt,(x,left,right) in zip(c.keyframe_points,points):
            pt.co.x=2.+(x-a0)*factor
            pt.handle_left.x=2.+(left-a0)*factor
            pt.handle_right.x=2.+(right-a0)*factor
        c.update()
        a.update_tag()

carrier=make('Flight path')
root.parent=carrier
cam=make('First Light',bpy.data.cameras.new('Anamorphic gate'))
sc.camera=cam
d=cam.data
d.sensor_fit='HORIZONTAL'
d.sensor_width=36.
d.clip_start=.0019
d.clip_end=32000.
d.dof.use_dof=True
d.dof.aperture_blades=9
d.dof.aperture_ratio=1.24
stage=Stage(base/'sky')
wheels=[(sc.objects['CTRL_TJ_'+w+'Wheel_'+side],rad) for w,rad in [('Main',.3475),('Front',.1875)]for side in 'LR']

def axle_origins():
    """Keep the wheel centres stationary through a shutter interval.

    Some meshes and curves share a distant construction origin. Interpolation
    between two rotating transforms otherwise makes the tyre centre trace a
    chord. Shift each render copy's origin while preserving world coordinates
    and the material's original Object coordinates.
    """
    mats={}
    for hub,_ in wheels:
        for part in hub.children:
            assert part.type in {'MESH','CURVE'} and not part.constraints and not part.children
            local=part.matrix_parent_inverse@part.matrix_basis
            shift=local.inverted().translation
            if shift.length<.0001:
                continue
            part.data=part.data.copy()
            part.data.transform(Matrix.Translation(-shift))
            part.matrix_parent_inverse=local@Matrix.Translation(shift)@part.matrix_basis.inverted()
            for slot in part.material_slots:
                mat=slot.material
                if not mat or not mat.node_tree:
                    continue
                tag=(mat.name,tuple(round(v,6) for v in shift))
                if tag not in mats:
                    copy=mat.copy()
                    nt=copy.node_tree
                    for tc in [n for n in nt.nodes if n.type=='TEX_COORD' and n.object is None]:
                        src=tc.outputs['Object']
                        targets=[link.to_socket for link in src.links]
                        if not targets:
                            continue
                        add=nt.nodes.new('ShaderNodeVectorMath')
                        add.operation='ADD'
                        add.inputs[1].default_value=shift
                        nt.links.new(src,add.inputs[0])
                        for to in targets:
                            nt.links.new(add.outputs[0],to)
                    mats[tag]=copy
                slot.material=mats[tag]

if any(idx>=465 for idx in frames):
    axle_origins()

def key_pose(ob,loc,rot,f,prev):
    ob.location=loc
    ob.rotation_quaternion=rot if prev is None or rot.dot(prev)>=0 else -rot
    ob.keyframe_insert(data_path='location',frame=f)
    ob.keyframe_insert(data_path='rotation_quaternion',frame=f)
    return ob.rotation_quaternion.copy()

def set_path(shot):
    for ob in (carrier,cam):
        ob.animation_data_clear()
    for ob,_ in wheels:
        ob.delta_rotation_euler=(0,0,0)
        for c in list(curves(ob.animation_data.action)):
            if c.data_path=='delta_rotation_euler':
                ob.animation_data.action.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves.remove(c)
    retime(shot)
    prev=prior=None
    params={}
    for f in range(1,shot.count+3):
        idx=f-2+shot.start
        z=settle.evaluate(f)
        offset,rot,p,q,lens,focus,stop,wheel=move(shot,idx,z)
        prev=key_pose(carrier,offset,rot,f,prev)
        prior=key_pose(cam,p,q,f,prior)
        params[idx]=(lens,focus,stop)
        if wheel is not None:
            for ob,rad in wheels:
                curve=curves(ob.animation_data.action)[0]
                # Match the art-directed travelling set. Preserve the original spin on the taxi close-up.
                ob.delta_rotation_euler[1]=wheel/rad-curve.evaluate(f)
                ob.keyframe_insert(data_path='delta_rotation_euler',index=1,frame=f)
    for ob in [carrier,cam]+[w[0]for w in wheels]:
        for c in curves(ob.animation_data.action):
            if ob not in [carrier,cam] and c.data_path!='delta_rotation_euler':
                continue
            for pt in c.keyframe_points:
                pt.interpolation='LINEAR'
            c.update()
    return params

for shot in SHOTS:
    subset=sorted(k for k in frames if shot.start<=k<shot.stop and
                  (args.again or not (dest/f'{k:04d}.json').is_file() or not (dest/f'{k:04d}.png').is_file()))
    if not subset:
        continue
    print('SHOT',shot.name,len(subset),flush=True)
    stage.prepare(shot.name)
    table=set_path(shot)
    for idx in subset:
        start=time.monotonic()
        sc.frame_set(idx-shot.start+2)
        stage.levels(shot.position(idx))
        d.lens,d.dof.focus_distance,d.dof.aperture_fstop=table[idx]
        bpy.context.view_layer.update()
        image=dest/f'{idx:04d}.png'
        tmp=dest/f'{idx:04d}.render.png'
        r.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        tmp.replace(image)
        elapsed=time.monotonic()-start
        record=dict(shot=shot.name,index=idx,original_pose=shot.pose(idx),camera=[list(v) for v in cam.matrix_world],
                    carrier=[list(v) for v in carrier.matrix_world],lens=d.lens,focus=d.dof.focus_distance,
                    stop=d.dof.aperture_fstop,exposure=sc.view_settings.exposure,seconds=round(elapsed,3),
                    width=r.resolution_x,height=r.resolution_y,sha256=sha(image),samples=cc.samples,
                    motion_blur=r.use_motion_blur,source=AIRCRAFT)
        image.with_suffix('.json').write_text(json.dumps(record)+'\n')
        print('DONE',shot.name,idx,round(elapsed,2),flush=True)
assert sha(source)==AIRCRAFT
