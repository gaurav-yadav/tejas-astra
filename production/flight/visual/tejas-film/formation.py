"""Air-to-air inserts for the long cut. Render in a separate CPU process.
Paths and relative distances are choices for the camera. Both aircraft share the
unchanged H01 geometry. The second uses the studio's fictional 5086 numerals.
"""
from pathlib import Path
import os,sys,re,json,time,math,argparse
from math import radians,pi,cos,sin
import bpy
from mathutils import Euler,Vector as V,Quaternion
rootdir=Path.cwd().resolve()
main=rootdir/'production/flight/visual/tejas-film'
sys.path[:0]=[str(main),str(main.parent/'hardware-h01')]
from hardware import root,scene as sc,sha
from light import Stage,aim
from airfield import node,feed
from cut import AIRCRAFT,FPS,ramp,ease,mix,FORMATION,EXTRA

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
assert re.fullmatch('formation[a-z0-9-]*',opt.folder)
dest=base/opt.folder
assert dest.resolve().parent==base.resolve()
dest.mkdir(exist_ok=True)
# Film inserts are numbered independently of the seventy-second edit.
cuts={s.name:(s.start,s.stop,s.first,s.last) for s in FORMATION}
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

def numbers():
    """Reuse the project's split fin and cover artwork on the distant double."""
    art=rootdir/'production/art/Tejas-Mk1'
    copies={}
    for group,orig,uv,names in (
        ('Tail','TJ • V20 • Fin','UV_Fin',('FinPaint','Rudder')),
        ('Covers','TJ • Covers • LA-5097','UV_Covers',('DoorDigits',))):
        common=bpy.data.images.load(str(art/'Textures/IAF'/(group+'.png')),check_existing=False)
        ident=bpy.data.images.load(str(art/'Liveries/Slate-5086'/(group+'.png')),check_existing=False)
        for tag in names:
            mat=bpy.data.materials['M_TJ_'+tag]
            extra=copies[mat]=mat.copy()
            extra.name='Formation • 5086 • '+tag
            nt=extra.node_tree
            old=[n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name==orig]
            assert old,(tag,[n.image.name for n in nt.nodes if n.type=='TEX_IMAGE' and n.image])
            for n in old:n.image=common
            texcoord=next(n for n in nt.nodes if n.type=='UVMAP' and n.uv_map==uv)
            ink=node(nt,'TexImage',{0:texcoord.outputs[0]},image=ident,extension='CLIP')
            out=nt.nodes['Principled BSDF'].inputs['Base Color']
            composite=node(nt,'MixRGB',{0:ink.outputs['Alpha'],1:out.links[0].from_socket,2:ink.outputs['Color']})
            feed(nt,out,composite.outputs[0])
    return copies

def duplicate():
    # Copy transforms only. Every vertex still comes from the approved master.
    hidden=set(bpy.data.collections['Review • Horizon and fill'].all_objects)
    parts={o for o in (root,*root.children_recursive) if o not in hidden and o.type!='CAMERA'}
    children={o:o.copy() for o in parts if o.name in bpy.context.view_layer.objects}
    labels=numbers()
    replaced=set()
    for old,other in children.items():
        sc.collection.objects.link(other)
        if old!=root:
            other.parent=children[old.parent]
            # Blender resets the bind transform when we assign the new parent.
            other.matrix_parent_inverse=old.matrix_parent_inverse.copy()
        for c in other.constraints:
            if c.type=='STRETCH_TO':c.target=children[c.target]
        for m in other.modifiers:
            if m.type=='BOOLEAN' and m.object in children:m.object=children[m.object]
        for s in other.material_slots:
            if s.material in labels:
                oldmat=s.material
                s.link='OBJECT'
                s.material=labels[oldmat]
                replaced.add(oldmat)
    assert replaced==set(labels.keys())
    sc.frame_set(416)
    bpy.context.view_layer.update()
    diff=[]
    for old,new in children.items():
        if old.hide_render:continue
        err=max(abs(x-y) for a,b in zip(old.matrix_world,new.matrix_world) for x,y in zip(a,b))
        if err>.00005:diff.append((err,old.name))
    assert not diff,sorted(diff,reverse=True)[:8]
    print('Wingman',len(children),'linked parts,',len(replaced),'identity materials',flush=True)
    return children[root]

stage=Stage(base/'sky')
bpy.context.view_layer.update()
wing=duplicate()
lead_path=obj('Path 5097')
wing_path=obj('Path 5086')
root.parent=lead_path
wing.parent=wing_path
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
stage.prepare('delta')
stage.levels(.22)
sun=next(o for o in stage.lamps if o.data.type=='SUN')
world,rot,land=stage.sets['air']
nt=world.node_tree
env=next(n for n in nt.nodes if n.type=='TEX_ENVIRONMENT')
env.image=bpy.data.images.load(str(base/'sky/grasslands_sunset_8k.hdr'),check_existing=True)
rot.inputs[1].default_value=(0.,0.,.008)
sky=nt.nodes['Background']
sky.inputs[1].default_value=.64
fall=next(n for n in nt.nodes if n.type=='MAP_RANGE')
fall.inputs[1].default_value=.015
fall.inputs[2].default_value=.053
slope=node(nt,'MapRange',{0:fall.inputs[0].links[0].from_socket,1:-.081,2:.028},clamp=True,interpolation_type='SMOOTHSTEP')
mist=node(nt,'MixRGB',{0:slope.outputs[0],1:(.79/.64,.904/.64,1.036/.64,1.),2:(2.337,1.644,1.284,1.)})
for n in nt.nodes:
    if n.type=='MIX_RGB' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node==fall:
        feed(nt,n.inputs[1],mist.outputs[0])
sun.data.color=(1.,.535,.252)
sun.data.angle=radians(1.1)
sun.data.energy=4.14
# The key also strikes the second jet. Soft return cards follow the camera side.
for mount in (root,wing):
    stage.box(V((.22,0.,1.7)),V((1.05,-6.46,.14)),12.,4.62,216.,(.747,.848,1.),0.,mount)
    stage.box(V((1.,0.,2.2)),V((-2.79,2.91,4.13)),8.,1.51,238.,(1.,.654,.347),7.,mount)

def orient(bank,pitch,yaw):
    return Euler(tuple(radians(a) for a in (bank,-pitch,yaw)),'XYZ').to_quaternion()

def path(name,u,seconds):
    s=ease(u,.49)
    t=seconds
    def pose(p,bank,pitch,yaw):
        # The focus of the turn sits within the jet, above the compressed root pivot.
        q=orient(bank,pitch,yaw)
        return V(p)-q@V((0.,0.,1.92)),q
    def local(body,v):
        return body[0]+body[1]@V(v)
    def frame(p,target,lens,f,roll,focus):
        q=aim(p,target,roll)
        distance=(V(focus)-p).dot(q@V((0,0,-1)))
        return lead,second,(p,q),(lens,distance,f)
    if name=='glint':
        # Close tracking from ahead of the intake to abeam the sill.
        loc=V((-468.+t*85.,-77.-t*4.,1128.+t*3.))
        lead=pose(loc,18.-15.*s,3.88-.52*s,-2.86)
        second=pose(loc+V((2.,49.,33.)),12.,3.,-3.)
        target=local(lead,(2.12+.67*s,-.187,2.316-.242*s))
        ray=V((.754-.591*s,-1.,.263-.291*s)).normalized()
        pos=target+ray*(10.37+5.69*s)
        return frame(pos,target,52.-1.8*s,4.,-4.3+4.6*s,local(lead,(2.921,-.358,2.326)))
    if name=='company':
        # The camera drops back as 5086 eases into view above the port side.
        loc=V((-34.+t*84.1,-81.-t*2.5,1144.+t*3.1))
        lead=pose(loc,2.9+12.2*s,3.45+.45*s,-1.53)
        gap=V((8.4+3.82*s,21.+1.82*s,2.24+1.663*s))
        second=pose(loc+gap,2.1+10.18*ramp(.18,1.,u),3.62+.734*s,-1.36)
        p=loc+V((15.8+5.36*s,-18.7-12.98*s,.59+13.4*s))
        target=loc+gap*(.287+.101*s)+V((.77-.491*s,0.,.168))
        return frame(p,target,32.49+10.26*s,7.1,-1.41+7.62*s,loc+V((1.44,0,.29)))
    if name=='break':
        # A longer lens stays with the nearer tail as the other plane banks away.
        loc=V((-152.+t*80.3,-108.-t*2.11-.46*t*t,983.+t*2.9))
        v=max(0.,t-1.2)
        lead=pose(loc,15.-7.5*s,3.14+.533*s,-1.51-.65*t)
        gap=V((12.2+.241*t-.015*v**3,22.82+.29*t+.116*v**3,3.91+.16*t+.323*v*v))
        second=pose(loc+gap,12.-68.*ramp(.08,.76,u),3.84+3.1*s,-1.41-.53*t+.245*v*v)
        p=loc+V((-46.-31.*s,-12.7+11.53*s,6.18+5.7*s))
        target=loc+gap*(.463-.016*s)+V((1.,0.,.358+.335*s))
        return frame(p,target,55.8-14.8*ramp(.3,1.,u),6.31,.6-3.64*s,loc+V((-1.,4.,1.)))
    raise ValueError(name)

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
    azimuth={'glint':112.,'company':122.,'break':23.}[name]
    rot.inputs[2].default_value=(0.,0.,radians(-35.95-azimuth))
    az,el=radians(azimuth),radians(5.4)
    sun.rotation_quaternion=aim((cos(az)*cos(el),sin(az)*cos(el),sin(el)),(0.,0.,0.))
    sc.view_settings.exposure={'glint':-.294,'company':-.38,'break':-.541}[name]
    objs=(lead_path,wing_path,camera)
    for ob in objs:ob.animation_data_clear()
    previous=[None]*3
    optics={}
    for i in range(start-1,end+1):
        u=(i-start)/(end-start-1)
        t=mix(first,last,u)
        a,b,lens,details=path(name,u,(i-start)/FPS)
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
                  width=r.resolution_x,height=r.resolution_y,samples=cc.samples,
                  device=cc.device,blur=r.use_motion_blur,seconds=round(time.monotonic()-then,3))
        img.with_suffix('.json').write_text(json.dumps(info)+'\n')
        print('DONE',name,i,info['seconds'],flush=True)
assert sha(src)==AIRCRAFT
