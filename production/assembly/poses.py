"""Offline captures only. Use the same cameras on the parent and review copy.
The two profile views use a similarity fit on the pale nose point and exhaust rim.
Obliques are weak-perspective estimates from those points plus the apparent wingtip span.
No wheel position contributes to a camera fit. Never save this temporary scene.
"""
from pathlib import Path
import math, bpy, sys, json, hashlib
import numpy as np
from mathutils import Vector as V, Matrix as M
src=Path(bpy.data.filepath)
base=Path.cwd()/'production'
assert bpy.app.background and src.stem.startswith(('Tejas-P4-r10','Tejas-P5-r'))
revision=src.stem[6:]
sha=hashlib.sha256(src.read_bytes()).hexdigest()
assert json.loads((src.parent/'evidence'/revision/'study.json').read_text())['sha256']==sha
args=sys.argv[sys.argv.index('--')+1:]
task=args[0]
tmp=base.parent/'.research'/'consolidate-17'
out=src.parent/'evidence'/revision
if task=='draft':out=src.parent/'draft'
if task=='movie':out=tmp/'film'/revision
out.mkdir(parents=True,exist_ok=True)
exec((base/'motion_studio.py').read_text())
floor=studio()
floor.hide_render=True
root=sc.objects['TJ • Root']
cd=bpy.data.cameras.new('Gear review')
cam=bpy.data.objects.new('Fixed review',cd)
sc.collection.objects.link(cam)
sc.camera=cam
cd.type='ORTHO'
cd.sensor_fit='HORIZONTAL'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=20
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.render.film_transparent=False
sc.render.use_motion_blur=False
sc.cycles.samples={'movie':6,'draft':3}.get(task,7)
sc.cycles.seed=5
sc.cycles.use_animated_seed=False
def aim(right,up,target,width):
    r,u=V(right).normalized(),V(up).normalized()
    back=r.cross(u).normalized()
    cam.location=V(target)+back*35+root.matrix_world.translation
    cam.rotation_euler=M((r,u,back)).transposed().to_euler()
    cd.ortho_scale=width
def look(vec,target,width):
    q=(-V(vec)).to_track_quat('-Z','Y')
    aim(q@V((1,0,0)),q@V((0,1,0)),target,width)
def match(W,H,n,e,span=None):
    real=np.array([[6.6,1.73],[-6.58,2.02],[-5.71,4.4]])
    if span:
        # The near and far tip midpoints have a similar chord position.
        # Use only their difference. Fin height and the wheel spacing stay independent.
        ex=np.array([13.18,0.,-.29])
        d=np.linalg.norm(ex)
        ex/=d
        ey=np.array([0.,1.,0.])
        C=np.column_stack((ex,ey,np.cross(ex,ey)))
        B=np.column_stack(((np.array(n)-e)/d,np.array(span)/8.2))
        scale=np.linalg.svd(B,compute_uv=False)[0]
        values,vectors=np.linalg.eigh(scale**2*np.eye(2)-B@B.T)
        c=np.sqrt(max(values[-1],0))*vectors[:,-1]
        if c[1]>0:c=-c
        J=np.column_stack((B,c))@C.T
        shift=np.array(e)-J@np.array([-6.58,0,2.02])
    else:
        def axes(v,hand):
            unit=v/np.linalg.norm(v)
            return np.stack([unit,hand*np.array([-unit[1],unit[0]])],axis=1)
        d=real[1]-real[0]
        p=np.array(e)-np.array(n)
        scale=np.linalg.norm(p)/np.linalg.norm(d)
        B=scale*axes(p,-1 if n[0]>e[0] else 1)@axes(d,1).T
        shift=n-B@real[0]
        J=np.column_stack((B[:,0],np.zeros(2),B[:,1]))
    r=V(J[0]/scale)
    u=V(-J[1]/scale)
    assert abs(r.dot(u))<.0001
    target=r*((W*.5-shift[0])/scale)+u*((shift[1]-H*.5)/scale)
    aim(r,u,target,W/scale)
    print('MATCH',key,f,'px',round(scale,2),'cam',tuple(round(x,3)for x in r.cross(u)))
matches={
 'nw':(930,364,(164,175),(874,182)),
 'pf':(940,398,(875,103),(94,286)),
 'a75':(860,356,(749,119),(178,248),(-431,18)),
 'a90':(860,356,(697,132),(211,247),(-436,26)),
 'a99':(860,356,(677,134),(225,246),(-437,28)),
 'a107':(860,356,(658,136),(234,247),(-436,25)),
 'a117':(860,356,(637,140),(245,247),(-429,29)),
 'a125':(860,356,(624,144),(250,245),(-418,15))}
def compose(k):
    if k in matches:
        m=matches[k]
        match(*m)
        return m[0]*2,m[1]*2
    if k=='profile':aim((1,0,0),(0,0,1),(0,0,2.12),14.28);return 1440,532
    if k=='flank':aim((-1,0,0),(0,0,1),(0,0,2.12),14.28);return 1440,532
    if k=='side':aim((1,0,0),(0,0,1),(.83,0,1.25),7.58);return 1280,504
    if k=='other':aim((-1,0,0),(0,0,1),(.83,0,1.25),7.58);return 1280,504
    if k=='belly':aim((1,0,0),(0,-1,0),(.83,0,1.30),7.58);return 1280,604
    if k=='fore':look((1,-.015,-.035),(.6,0,1.25),4.38);return 1140,768
    if k=='rear':look((-1,-.095,-.14),(-.87,0,1.025),4.71);return 1140,768
    if k=='park':look((1,-.065,.161),(.25,0,.945),4.35);return 1140,746
    if k=='frontQ':look((1,-.295,.025),(.45,0,1.13),6.05);return 1280,680
    if k=='coverQ':look((1,-.305,-.046),(-1.35,-.92,.925),2.84);return 984,720
    if k=='reverseQ':look((1,.305,-.046),(-1.35,.92,.925),2.84);return 984,720
    if k=='mainOpp':look((1,.512,-.314),(-1.363,0,1.045),3.64);return 1140,744
    if k=='noseOpp':look((.255,.79,-.835),(3.03,0,1.059),3.08);return 1104,744
    if k=='main':look((1,-.512,-.314),(-1.363,0,1.045),3.64);return 1140,744
    if k=='nosePlan':aim((1,0,0),(0,-1,0),(3.035,0,1.03),2.87);return 1080,584
    if k=='nose':look((.255,-.79,-.835),(3.03,0,1.059),3.08);return 1104,744
    if k=='mainRear':look((-.622,.645,-.282),(-1.37,.67,1.048),3.65);return 1104,744
    if k in ('right','left'):
        look((.38,-.76 if k=='right' else .76,-.68),(.85,0,1.18),7.87)
        return 1280,632
    if k=='grazing':
        look((-.431,.92,-.165),(.66,0,1.34),8.54)
        return 1408,604
    if k=='wide':
        look((.82,-1,.25),(.01,0,1.82),14.31)
        return 1536,810
    if k=='glassL' or k=='glassR':
        look((.43,1 if k=='glassL' else -1,.36),(3.22,-.1,2.78),4.05);return 1120,688
    if k=='highGlass':
        look((.38,-.45,1),(3.04,-.30,2.72),4.3);return 1120,688
    if k=='lightFace':
        look((1,-.203,.021),(2.525,0,.735),1.89);return 1008,776
    if k=='contact':
        look((.188,1,.054),(.58,0,.62),6.48);return 1480,496
    if k=='stance':
        look((.146,1,.083),(.57,0,.72),6.36);return 1280,482
    if k=='steer':
        look((1,.24,.065),(2.78,0,.57),1.42);return 960,784
    if k=='wheelBoth':
        look((.135,1,-.024),(.57,0,.78),6.08);return 1168,416
    if k=='rest':
        look((1,-.17,.076),(.23,0,1.07),4.91);return 1032,658
    if k=='gearRoll':
        look((.23,-1,.084),(-1.43,-1.16,.732),2.1);return 960,732
    if k=='panelL' or k=='panelR':
        sg=1 if k=='panelL' else -1
        look((-.52,sg*.35,.91),(-4.63,sg*2.40,2.10),5.25);return 1060,738
    if k=='fin':
        look((-.49,-1,.245),(-5.18,0,3.33),4.62);return 1140,728
    if k=='fan':
        look((-1,-.105,.32),(-4.63,0,2.55),10.86);return 1260,580
    if k=='overallL' or k=='overallR':
        look((.67,1 if k=='overallL' else -1,.34),(.04,0,1.84),14.54);return 1452,772
    if k in ('backL','backR'):
        look((-.82,1 if k=='backL' else -1,.40),(0,0,1.92),14.58);return 1452,818
    if k=='top':aim((1,0,0),(0,1,0),(0,0,2.2),14.58);return 1480,936
    if k=='under':aim((1,0,0),(0,-1,0),(0,0,2.2),14.58);return 1480,936
    if k=='front':look((1,0,.018),(.1,0,2.1),9.62);return 1260,690
    if k=='tail':look((-1,0,.023),(.1,0,2.1),9.62);return 1260,690
    raise ValueError(k)
def shoot(f,k):
    sc.frame_set(f)
    w,h=compose(k)
    if task=='draft':w,h=w//2,h//2
    if task=='checks':
        w,h=(w*3//8)*2,(h*3//8)*2
        sc.cycles.samples=5
    floor.hide_render=not ((f<=217 or f>=577) and k in ('rest','contact','stance','steer','wheelBoth','gearRoll','wide','front','overallL','overallR','backL','backR'))
    if not floor.hide_render:
        floor.rotation_euler.z=math.atan2(cam.location.x,-cam.location.y)
    if task=='movie':
        w,h=(1280,512) if k=='side' else (1280,620)
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    dest=out/f'{k}_{f:03d}.png'
    if task!='draft':assert not dest.exists(),dest
    sc.render.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    print('SAVED',dest.name,flush=True)
for spec in args[1:]:
    key,frames=spec.split(':')
    for part in frames.split(','):
        vals=[int(x)for x in part.split('-')]
        for f in ([vals[0]] if len(vals)==1 else range(vals[0],vals[1]+1)):
            shoot(f,key)
assert hashlib.sha256(src.read_bytes()).hexdigest()==sha

