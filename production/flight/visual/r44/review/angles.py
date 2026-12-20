"""Matching tip views on 43 and copies derived directly from 43.
The bank crops keep the older orientation and scale, with one stated
local translation at the aft corner. The full views keep the global fit.
The frontal fit is from study 37. Camera variables use artwork space.
"""
from pathlib import Path
import bpy,json,math,sys
from types import ModuleType
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view as project
stage=Path('production/flight/motion/capture.py')
c=ModuleType('tipcamera')
c.__file__=str(stage)
exec(compile(stage.read_text().split('\nfor job in jobs:')[0],str(stage),'exec'),c.__dict__)
assert c.info['revision']in ('mac-visual-r43','mac-visual-r44')
s,r,cam,sha,root=c.s,c.r,c.cam,c.sha,c.root
read=lambda p:json.loads(p.read_text())
base=Path('production/evidence')
bankPose=base/'mac-visual-r10/v10/day-bank.json'
frontPose=base/'mac-visual-r37/front-poses.json'
recipe=read(bankPose)['photos']['bank-day.png']['recipe']
front=read(frontPose)
mPath=Path('References/Finish-19/MoD-LA5018-first.jpg')
d=cam.data
s.camera=cam
d.sensor_fit='HORIZONTAL'
d.sensor_width=36
d.clip_start=.008
d.clip_end=700
for side,sig in [('R',-1),('L',1)]:
    for key,loc,aim,span in [
        ('high',(-.64,.83,.53),(-4.42,3.91,1.806),1.57),
        ('low',(-.8,1,-.425),(-4.42,3.91,1.794),1.57),
        ('over',(0,0,1),(-4.240,3.756,1.796),1.923),
        ('lens',(.471,.362,.76),(-3.989,3.971,1.801),1.24),
        ('leading',(1,.212,.155),(-3.891,3.929,1.827),1.463),
        ('edge',(-.163,1,.023),(-4.178,3.92,1.792),1.927),
        ('rear',(-.864,.736,.285),(-4.032,3.344,1.823),3.39),
        ('turn',(-.896,.73,.49),(-.56,.22,2.05),12.6),
        ('sideview',(-.27,1,.048),(-.1,0,2.03),14.94)]:
        c.lenses[key+side]=((loc[0],loc[1]*sig,loc[2]),(aim[0],aim[1]*sig,aim[2]),span)
c.lenses.update(top=((0,0,1),(0,0,1.601),15.8),tailAll=((-1,.069,.202),(-3.763,0,2.339),9.629),
                faceAll=((1,0,.066),(0,0,2.26),10.74))
def ortho(key):
    vec,target,span=c.lenses[key]
    vec=V(vec).normalized()
    cam.location=V(target)+35*vec
    cam.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
    d.ortho_scale=span
    return dict(direction=vec[:],target=target)
def bank(key):
    dims=[4096,2731]
    w,h=dims
    box={'bankR':[1860,130,432,252],'bankL':[3260,2348,432,252],'bank':[0,0,w,h]}[key]
    x,y,cw,ch=box
    d.ortho_scale=recipe['span']
    cam.matrix_world=Matrix(recipe['transform'])
    r.resolution_x,r.resolution_y=w,h
    bpy.context.view_layer.update()
    offset=[0,0];check={}
    if key!='bank':
        # Hold the proposed outboard trailing corner of the neutral wing
        # at its 43 position. No resizing of either crop or perspective fit.
        side=key[-1]
        a=V((-4.846,4.1*(1 if side=='L'else -1),1.7855))
        target=[2206,212] if side=='R' else [3645,2544]
        uv=project(s,cam,root.matrix_world@a)
        before=[uv.x*w,(1.-uv.y)*h]
        offset=[before[0]-target[0],before[1]-target[1]]
        check=dict(anchor=list(a),pixel=target,unadjusted=before)
    d.ortho_scale=recipe['span']*cw/w
    d.shift_x=(x+cw/2+offset[0]-w/2)/cw
    d.shift_y=(h/2-y-ch/2-offset[1])/cw
    r.resolution_x=c.width
    r.resolution_y=2*round(c.width*ch/cw*.5)
    bpy.context.view_layer.update()
    if check:
        uv=project(s,cam,root.matrix_world@a)
        px=[x+uv.x*cw,y+ch/2+(.5-uv.y)*cw*r.resolution_y/r.resolution_x]
        assert math.dist(px,target)<.08,(px,target)
    c.sun.rotation_euler=V((-.46,1.56,-.966)).to_track_quat('-Z','Y').to_euler()
    c.sun.data.angle=math.radians(1.2)
    c.sun.data.energy=4.72
    return dict(size=dims,path=str(mPath),crop=box,prior=sha(bankPose),file=sha(mPath),
                shift_native=offset,registration=check)
def head(key):
    data=front['views']['aw04']
    im=Path('References')/data['photo']
    assert sha(im)==data['photo_sha256']
    w,h=data['size']
    box={'awR':[234,945,336,196],'awL':[3180,910,336,196],'aw':[0,0,w,h]}[key]
    x,y,cw,ch=box
    p=data['fits']['weighted'];v=p['v']
    d.type='PERSP';d.lens=36*v[3]*p['range_art']/cw
    d.shift_x=(x+cw/2-v[4])/cw;d.shift_y=(v[5]-y-ch/2)/cw
    cam.location=p['origin'];cam.rotation_euler=Matrix(p['basis']).transposed().to_euler()
    r.resolution_y=2*round(c.width*ch/cw*.5)
    bpy.context.view_layer.update()
    errors=[]
    for k,(a,b)in p['predicted'].items():
        q=project(s,cam,root.matrix_world@V(front['coordinates'][k]))
        errors.append(math.hypot(x+q.x*cw-a,y+ch/2+(.5-q.y)*r.resolution_y*cw/r.resolution_x-b))
    assert max(errors)<.15,max(errors)
    return dict(size=[w,h],path=str(im),crop=box,prior=sha(frontPose),file=sha(im),
                transfer_px=max(errors))
def render(view,f):
    rake=view.endswith('!')
    key=view.rstrip('!')
    s.frame_set(f);c.tanks.exclude=True
    d.type='ORTHO';d.shift_x=d.shift_y=0
    r.resolution_x,r.resolution_y=c.width,c.width*9//16
    c.light(False,rake)
    c.sun.rotation_euler=V((-.65,.84,-1.02)).to_track_quat('-Z','Y').to_euler()
    c.sun.data.angle=math.radians(4)
    if key.startswith('bank'):
        assert f==337
        params=bank(key)
    elif key.startswith('aw'):
        assert f==1
        params=head(key)
    else:params=ortho(key)
    bpy.context.view_layer.update()
    im=c.out/(view.replace('!','Rake')+f'-{f:04}.png')
    meta=im.with_suffix('.json')
    record=dict(source=c.info['sha256'],camera=sha(__file__),studio=sha(stage),kind=view,frame=f,
                size=[r.resolution_x,r.resolution_y],samples=s.cycles.samples,projection=d.type,recipe=params,
                transform=[list(row)for row in root.matrix_world.inverted()@cam.matrix_world],
                shift=[d.shift_x,d.shift_y],field=d.ortho_scale if d.type=='ORTHO'else d.lens,
                sun=[c.sun.data.energy,c.sun.data.angle,*c.sun.rotation_euler],raking=rake,clean=c.tanks.exclude)
    if meta.exists():
        assert read(meta)==json.loads(json.dumps(dict(record,image=sha(im)))),meta
        return
    r.filepath=str(im)
    bpy.ops.render.render(write_still=True)
    record['image']=sha(im)
    with meta.open('x')as fh:json.dump(record,fh,indent=1);fh.write('\n')
for job in c.jobs:
    key,poses=job.split(':')
    for f in poses.split(','):render(key,int(f))
assert sha(c.source)==c.info['sha256']
