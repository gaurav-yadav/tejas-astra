"""LA-5097 tail to gear-extension camera test, background CPU only."""
from pathlib import Path
import os,sys,re,json,time,math,argparse
from math import radians,pi,sin
import bpy
from mathutils import Euler,Vector as V
rootdir=Path.cwd().resolve()
main=rootdir/'production/flight/visual/tejas-film'
sys.path[:0]=[str(main),str(main.parent/'hardware-h01')]
from hardware import root,scene as sc,sha
from light import Stage,aim
from cut import AIRCRAFT,FPS,ramp,mix

src=Path(bpy.data.filepath).resolve()
assert bpy.app.background and src==rootdir/'Tejas-Mk1.blend' and sha(src)==AIRCRAFT
base=Path(os.environ.get('TEJAS_FILM_ROOT',rootdir)).resolve()
assert rootdir==base or rootdir.is_relative_to(base/'.research')
base=base/'.research/tejas-film'
p=argparse.ArgumentParser()
p.add_argument('folder')
p.add_argument('width',type=int)
p.add_argument('samples',type=int)
p.add_argument('frames',nargs='+')
p.add_argument('--cycles-device',choices=['CPU'],required=True)
p.add_argument('--proof',action='store_true')
opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert re.fullmatch('formation-return[a-z0-9-]*',opt.folder)
if opt.folder=='formation-returnhd':
    assert opt.width==1920 and opt.samples==16 and not opt.proof
dest=base/opt.folder
assert dest.resolve().parent==base.resolve()
dest.mkdir(exist_ok=True)
# The insert leads straight into the original gear shot at pose 468.
cuts={'return':(0,60,449.,467.)}
EXTRA=60
def selected():
    indices=set()
    for item in opt.frames:
        name,_,n=item.partition('@')
        if name in cuts or name=='all':
            for key,(a,b,_,_) in cuts.items():
                if name not in (key,'all'):continue
                if n:
                    indices.update(round(mix(a,b-1,i/(int(n)-1))) for i in range(int(n)))
                else:
                    indices.update(range(a,b))
        else:
            a,sep,b=name.partition('-')
            indices.update(range(int(a),int(b or a)+1))
    assert 0<=min(indices) and max(indices)<EXTRA
    return indices

frames=selected()
r=sc.render
r.resolution_percentage=100
r.resolution_x=opt.width
r.resolution_y=round(opt.width*804/1920)
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8' if opt.proof else '16'
r.image_settings.compression=19
r.use_stamp=r.film_transparent=False
r.use_motion_blur=not opt.proof
r.motion_blur_shutter=.45
r.use_persistent_data=True
sc.render.fps=FPS
cc=sc.cycles
cc.device='CPU'
cc.use_denoising=True
cc.denoiser='OPENIMAGEDENOISE'
if hasattr(cc,'denoising_use_gpu'):cc.denoising_use_gpu=False
cc.samples=opt.samples
cc.adaptive_min_samples=min(5,opt.samples)
cc.use_adaptive_sampling=True
cc.adaptive_threshold=.032
cc.seed=72
cc.use_animated_seed=False
cc.max_bounces=5
cc.diffuse_bounces=2
cc.glossy_bounces=2
cc.transparent_max_bounces=9
cc.sample_clamp_indirect=4.
print('Device',cc.device,'GPU denoise',getattr(cc,'denoising_use_gpu',False),'samples',cc.samples,flush=True)

def obj(name,data=None):
    ob=bpy.data.objects.new(name,data)
    sc.collection.objects.link(ob)
    ob.rotation_mode='QUATERNION'
    return ob

stage=Stage(base/'sky')
bpy.context.view_layer.update()
lead_path=obj('Path 5097')
centre_path=obj('Lens reference')
root.parent=lead_path
camera=obj('Formation camera',bpy.data.cameras.new('Formation gate'))
d=camera.data
sc.camera=camera
d.sensor_fit='HORIZONTAL'
d.sensor_width=36.
d.clip_start=.03
d.clip_end=30000.
d.dof.use_dof=True
d.dof.aperture_blades=9
d.dof.aperture_ratio=1.3
stage.prepare('extend')
stage.levels(0.)
def orient(bank,pitch,yaw):
    return Euler(tuple(radians(a) for a in (bank,-pitch,yaw)),'XYZ').to_quaternion()

def path(seconds):
    # The final reference is the very first frame of the fixed gear-extension shot.
    # Extrapolate its velocity one frame back, and pull away from the serial.
    w=seconds/2.5
    t=seconds-2.5
    v=(seconds-2.5)*FPS/119.
    end=.56*v
    s=.095*w+.905*ramp(0.,1.,w)
    a=1.-s
    spin=orient(6.18-8.91*end+1.2*a,3.91+2.36*end-.51*a,2.539-6.4*a)
    loc=V((541.+61.*t,0.,1117.-21.8*t))
    centre=V((mix(-4.52,.116+.028*end,s),.022*a,mix(3.079,2.403-.821*end,s)))
    target=loc+spin@centre
    ray=V((mix(-.686,-.497+1.137*end,s)+.237*sin(pi*w),1.,mix(.131,-.537+.316*end,s))).normalized()
    width=mix(5.16,17.38-1.594*end,s)
    lens=mix(52.5,65.71,s)
    p=target+ray*(width*lens/36.)
    rotation=aim(p,target,mix(1.12,-2.97+3.871*end,s))
    focus=(target-p).length
    return (loc,spin),(target,spin),(p,rotation),(lens,focus,mix(6.28,5.33,s))

def key(ob,t,pose,prev):
    p,q=pose
    if prev is not None and prev.dot(q)<0:q=-q
    ob.location=p
    ob.rotation_quaternion=q
    ob.keyframe_insert(data_path='location',frame=t)
    ob.keyframe_insert(data_path='rotation_quaternion',frame=t)
    return q

for name,(start,end,first,last) in cuts.items():
    todo=[i for i in range(start,end)if i in frames and not all((dest/f'{i:04d}.{ext}').exists()for ext in ('json','png'))]
    if not todo:continue
    objs=(lead_path,centre_path,camera)
    for ob in objs:ob.animation_data_clear()
    previous=[None]*3
    optics={}
    for i in range(start-1,end+1):
        u=(i-start)/(end-start-1)
        t=mix(first,last,u)
        a,b,lens,details=path((i-start)/FPS)
        for j,(ob,transform) in enumerate(zip(objs,(a,b,lens))):
            previous[j]=key(ob,t,transform,previous[j])
        optics[i]=(t,details)
    for ob in objs:
        action=ob.animation_data.action
        for curve in action.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves:
            for point in curve.keyframe_points:point.interpolation='LINEAR'
            curve.update()
    r.motion_blur_shutter=.45*(last-first)/(end-start-1)
    for i in todo:
        t,details=optics[i]
        sc.frame_set(math.floor(t),subframe=t%1.)
        d.lens,d.dof.focus_distance,d.dof.aperture_fstop=details
        stage.levels((i-start)/(end-start-1))
        bpy.context.view_layer.update()
        then=time.monotonic()
        tmp=dest/f'{i:04d}.part.png'
        r.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        img=dest/f'{i:04d}.png'
        tmp.replace(img)
        info=dict(index=i,shot=name,source=AIRCRAFT,frame=t,sha256=sha(img),
                  camera=[list(v) for v in camera.matrix_world],
                  carrier=[list(v) for v in lead_path.matrix_world],lens=d.lens,
                  width=r.resolution_x,height=r.resolution_y,samples=cc.samples,
                  device=cc.device,blur=r.use_motion_blur,seconds=round(time.monotonic()-then,3))
        img.with_suffix('.json').write_text(json.dumps(info)+'\n')
        print('DONE',name,i,info['seconds'],flush=True)
assert sha(src)==AIRCRAFT
