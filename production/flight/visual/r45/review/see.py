"""Study the soft lip between the keypad and the combiner from reference estimates
and provisional eye positions.
All cameras and lights used here exist only in the render job. Originals
and render settings in the saved aircraft are untouched.
"""
from pathlib import Path
import bpy,sys,math,json
from mathutils import Vector,Matrix
i=sys.argv.index('--')+4
jobs=sys.argv[i:]
from types import ModuleType
sys.path.insert(0,str(Path(__file__).resolve().parent))
program=Path('production/flight/motion/capture.py')
c=ModuleType('shroud')
c.__file__=str(program)
exec(compile(program.read_text().split('\nfor job in jobs:')[0],str(program),'exec'),c.__dict__)
s,r,root,cam,sha,out=c.s,c.r,c.root,c.cam,c.sha,c.out
import locate
from locate import fit
assert c.info['revision']in ('mac-visual-r44','mac-visual-r45')
r.use_persistent_data=True
views=dict(brow=((2.913,0,2.681),(3.347,0.,2.55),31.),
    shoulderL=((2.927,.121,2.649),(3.356,0,2.553),33.),
    shoulderR=((2.927,-.121,2.649),(3.356,0,2.553),33.),
    port=((3.064,.181,2.651),(3.356,0.,2.552),33.),
    star=((3.064,-.181,2.651),(3.356,0.,2.552),33.),
    under=((3.012,.02,2.472),(3.345,0.,2.556),40.),
    ridge=((2.997,0.,2.563),(3.36,0.,2.565),26.),
    glass=((2.946,0.,2.704),(3.341,0.,2.601),48.),
    barrel=((3.088,-.131,2.69),(3.364,0.,2.58),29.))
c.views.LOOKS.update(left=(0,-18,72),right=(0,-18,72),pilot=(0,-18,62),low=(0,-13,68),high=(0,-26,69))
offsets=dict(left=(0,.067,.012),right=(0,-.067,.012),low=(0,0,-.052),high=(0,0,.047))
env=[n.inputs[1]for n in c.haze.node_tree.nodes if n.type=='BACKGROUND']
env.extend(n.inputs[1]for m in bpy.data.materials if m.name.startswith('Review · ')and m.node_tree
        for n in m.node_tree.nodes if n.type=='EMISSION')
levels=[v.default_value for v in env]
def light(k):
    c.light(True,False)
    gain=.207 if k.endswith('Dim')else 1.86 if k.endswith('Sun')and k.removesuffix('Sun')in locate.picks else 1.
    for n,(power,_)in c.lights.items():s.objects[n].data.energy=power*gain
    for port,base in zip(env,levels):port.default_value=base*gain
    if k.endswith('Sun'):
        sg=-1. if 'star' in k else 1.
        c.sun.rotation_euler=Vector((.49,-sg*.76,-1.)).to_track_quat('-Z','Y').to_euler()
        c.sun.data.energy=4.35
        c.sun.data.angle=math.radians(6)
    return dict(base=gain,sun=c.sun.data.energy,angles=list(c.sun.rotation_euler)if c.sun.data.energy>0 else None)
for k in jobs:
    ref=k.removesuffix('Sun')
    frame=1 if ref in locate.picks or k=='deck' else 73 if k=='open'else 373
    frame=dict(start=1,retract=289,landing=601,rest=673).get(k,frame)
    s.frame_set(frame)
    dest=out/f'{k}-{frame:04d}.png'

    meta={}
    s.camera=cam
    d=cam.data
    d.type='PERSP'
    d.sensor_fit='HORIZONTAL'
    d.sensor_width=36
    d.shift_x=d.shift_y=0.
    r.resolution_x=c.width
    r.resolution_y=c.width*9//16
    illum=light(k)
    v=k.removesuffix('Sun').removesuffix('Dim')
    if ref in locate.picks:
        img,(x,y,w,h),_,_=locate.picks[ref]
        q,method=locate.pose(ref)
        native=method['native']
        cam.location=q[:3]
        cam.rotation_euler=Matrix(fit.frame(q).tolist()).to_euler()
        d.lens=36*q[-1]/w
        d.shift_x=(x+w*.5-native[0]*.5)/w
        d.shift_y=(native[1]*.5-y-h*.5)/w
        assert c.width*h%w==0
        r.resolution_y=c.width*h//w
        photo=Path('References/Cockpit-19')/img
        meta.update(photo=str(photo),photo_digest=sha(photo),fit=method,crop=[x,y,w,h])
    elif v in views:
        eye,centre,hfov=views[v]
        cam.location=eye
        cam.rotation_euler=(Vector(centre)-cam.location).to_track_quat('-Z','Y').to_euler()
        d.lens=18/math.tan(math.radians(hfov*.5))
    else:
        view='panel' if v in ('start','retract','landing','rest','open')else v
        c.views.aim(cam,view)
        cam.location=Vector(c.views.EYE)+Vector(offsets.get(view,(0.,0.,0.)))
    bpy.context.view_layer.update()
    mat=root.matrix_world.inverted()@cam.matrix_world
    if ref in locate.picks:
        from bpy_extras.object_utils import world_to_camera_view
        import numpy as np
        p=world_to_camera_view
        def projected(v):
            uv=p(s,cam,root.matrix_world@Vector(v))
            return [x+w*uv.x,y+h*(1-uv.y)]
        a=np.array([projected(locate.position(t))for t in method['keys']['picks']])
        err=np.linalg.norm(a-method['keys']['estimated'],axis=1)
        assert err.max()<.014,err
        lip=s.objects['SM_TJ_In_Lip']
        m=root.matrix_world.inverted()@lip.matrix_world
        trace=[projected(m@pt.co)for pt in lip.data.vertices[84:126]]
        meta.update(transfer_px=float(err.max()),outer_ring_px=np.array(trace).round(2).tolist())
    r.filepath=str(dest)
    record=dict(source=c.info['sha256'],lens=k,frame=frame,light=illum,
        samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],projection=d.type,
        transform=[list(row)for row in mat],lens_mm=d.lens,shift=[d.shift_x,d.shift_y],
        capture=sha(__file__),calibration=sha(locate.__file__),base=sha(c.__file__),eyes=sha(c.views.__file__),**meta)
    if dest.with_suffix('.json').exists():
        assert json.loads(dest.with_suffix('.json').read_text())==json.loads(json.dumps(dict(record,image=sha(dest))))
        continue
    bpy.ops.render.render(write_still=True)
    record['image']=sha(dest)
    dest.with_suffix('.json').write_text(json.dumps(record,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
