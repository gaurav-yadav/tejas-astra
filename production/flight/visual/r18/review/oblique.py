"""Test the inside and outside of the same pane in two reference families.
The LIMA mounts already existed in the earlier cockpit study. Neither those
cameras nor the WAC fits below use the new markings for registration.
"""
import bpy,json,math,sys
from pathlib import Path
import numpy as np
from mathutils import Matrix,Quaternion,Vector

idx=sys.argv.index('--')+4
jobs=sys.argv[idx:]
sys.argv[idx:]=['glassL:1']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import root,r,cam,s,out,sha
r.use_persistent_data=False
prior=Path('production/evidence/mac-cockpit-r04/angles-r04.json')
probes=json.loads(prior.read_text())['views']
# Rough picks on the WAC source. Use the two rim ends and two arc
# extrema first, then the fixed screen, one upright and the aft shell.
photo=np.array([[1030,194],[925,997],[531,548],[849,114],[1060,978],
                [1447,486],[854,579],[298,974],[526,1030],[309,383]],float)
wt=np.array([[1,1],[1,1],[1,.15],[.12,1],[.55,.55],[.25,.5],[.36,.42],
             [.4,.35],[.1,.60],[.2,.3]])
target=np.array([3.50,-.56,2.76])

def points(key):
    o=s.objects['SM_TJ_'+key]
    m=root.matrix_world.inverted()@o.matrix_world
    return np.array([m@v.co for v in o.data.vertices])
def axes(q):
    a,e,t=q[:3]
    sin,cos=math.sin,math.cos
    axis=np.array([sin(a)*cos(e),-cos(a)*cos(e),sin(e)])
    right=np.array([cos(a),sin(a),0.])
    up=np.cross(axis,right)
    return np.stack([cos(t)*right+sin(t)*up,-sin(t)*right+cos(t)*up,axis],axis=1)
def project(v,q):
    val=(v-target)@axes(q)
    slope=q[6] if len(q)==7 else 0
    return val[...,:2]*[q[3],-q[3]]/(1-val[...,2:3]*slope)+q[4:6]
def solve(depth):
    glass=points('Canopy')
    screen=points('Screen')[-41:]
    rail=points('In_CrownUpright_R')
    n=10 if depth else 7
    def observe(q):
        whole=project(glass,q)
        v=whole[:41]
        fixed=project(screen,q)
        corners=project(rail,q)
        far=whole[-41:]
        return np.stack([v[0],v[40],v[v[:,0].argmin()],v[v[:,1].argmin()],fixed[40],
            fixed[fixed[:,1].argmin()],corners[corners[:,1].argmin()],far[40],
            whole[whole[:,1].argmax()],far[far[:,1].argmin()]])
    q=np.array([.71,-.19,.01,1045.,728.,543.,.23])[:7 if depth else 6]
    # Perturb and refit the camera only. The glazing itself is never changed.
    for _ in range(18):
        a=observe(q)
        residual=((photo-a)*wt)[:n]
        J=np.array([((observe(q+d)-a)*wt)[:n].ravel() for d in np.eye(len(q))*1e-4]).T*10000
        q+=np.linalg.lstsq(J,residual.ravel(),rcond=None)[0]*.85
    origin=target+axes(q)[:,2]*(1/q[6] if depth else 32.)
    cam.location=Vector(origin.tolist())
    cam.rotation_euler=Matrix(axes(q).tolist()).to_euler()
    w,h=1496,1104
    d=cam.data
    d.type='PERSP' if depth else 'ORTHO'
    if depth:
        assert .06<q[6]<.6
        d.lens=36*q[3]/(q[6]*w)
    else:d.ortho_scale=w/q[3]
    d.shift_x=(w*.5-q[4])/w
    d.shift_y=(q[5]-h*.5)/w
    return [0,0,w,h],dict(labels=['high end','low end','rim left extent','rim top','screen foot',
      'screen top','seat upright','back foot','bottom','back top'],photo=photo.tolist(),
      picks=observe(q).round(2).tolist(),weights=wt[:n].tolist(),parameters=q.tolist())
def inside(k):
    a=probes['mount' if k=='A3' else 'mount2']['camera'].copy()
    if k=='A1':
        # A lower outlook with more sky and a similar right offset.
        a.update(origin=[2.690,-.155,2.748],pitch=1.5,roll=-.95,hfov=90)
    yaw,tilt,roll,hfov=[math.radians(a[key]) for key in ['yaw','pitch','roll','hfov']]
    cam.location=Vector(a['origin'])
    normal=Vector((math.cos(yaw)*math.cos(tilt),math.sin(yaw)*math.cos(tilt),math.sin(tilt)))
    cam.rotation_euler=(normal.to_track_quat('-Z','Y')@Quaternion((0,0,1),roll)).to_euler()
    cam.data.type='PERSP'
    cam.data.lens=18/math.tan(hfov/2)
    return [0,0,1920,1080],dict(settings=a,prior=sha(prior))
for k in jobs:
    ext=k.startswith('W')
    f=73 if ext else 1
    s.frame_set(f)
    c.light(not ext,False)
    s.camera=cam
    d=cam.data
    d.sensor_fit='HORIZONTAL'
    d.shift_x=d.shift_y=0
    if ext:
        ref='Finish-19b/WAC-open.jpg'
        crop,opt=solve(k=='W')
    else:
        ref='Cockpit-19/LIMA-'+{'A1':'00m12s5','A3':'03m36s','A2':'03m07s5'}[k]+'.jpg'
        crop,opt=inside(k)
    r.resolution_x=c.width
    r.resolution_y=2*round(c.width*crop[3]/crop[2]/2)
    bpy.context.view_layer.update()
    path=out/f'{k}-{f:04d}.png'
    assert not path.exists()
    r.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    pose=dict(source=c.info['sha256'],image=sha(path),lens=k,frame=f,samples=s.cycles.samples,
        size=[r.resolution_x,r.resolution_y],projection=d.type,shift=[d.shift_x,d.shift_y],
        span=d.ortho_scale if d.type=='ORTHO'else None,lens_mm=d.lens if d.type=='PERSP'else None,
        transform=[list(row)for row in root.matrix_world.inverted()@cam.matrix_world],
        capture=sha(__file__),base=sha(c.__file__),photo=ref,crop=crop,photo_digest=sha(Path('References')/ref),
        method=opt)
    path.with_suffix('.json').write_text(json.dumps(pose,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
