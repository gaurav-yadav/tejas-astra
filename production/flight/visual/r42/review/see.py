"""Study the fitting above the centre display from reference estimates
and provisional eye positions.
All cameras and lights used here exist only in the render job. Originals
and render settings in the saved aircraft are untouched.
"""
from pathlib import Path
import bpy,sys,math,json
from mathutils import Vector,Matrix
i=sys.argv.index('--')+4
jobs=sys.argv[i:]
sys.argv[i:]=['wheel:145']
sys.path[:0]=[str(Path('production/flight/visual/r34/review').resolve()),str(Path('production/flight/motion').resolve())]
import capture as c
from capture import s,r,root,cam,sha,out
import register as fit
assert c.info['revision']in ('mac-visual-r41','mac-visual-r42')
fit.crops.update(frontBridge=('front',(460,190,512,288)),
    limaBridge=('lima',(510,792,512,288)),emptyBridge=('empty',(177,309,448,252)))
r.use_persistent_data=False
views=dict(returnFace=((2.913,0.,2.681),(3.392,0.,2.355),23.),
    returnLow=((2.913,0.,2.629),(3.392,0.,2.355),23.),
    portInside=((2.913,.067,2.693),(3.392,0.,2.355),24.),
    starInside=((2.913,-.067,2.693),(3.392,0.,2.355),24.),
    portFace=((3.01,.111,2.476),(3.389,.155,2.284),33.5),
    starFace=((3.01,-.111,2.476),(3.389,-.155,2.284),33.5),
    acrossL=((2.934,-.065,2.57),(3.39,.210,2.302),21.),
    acrossR=((2.934,.065,2.57),(3.39,-.210,2.302),21.),
    lowL=((2.978,.175,2.399),(3.39,.209,2.298),22.),
    lowR=((2.978,-.175,2.399),(3.39,-.209,2.298),22.),
    aboveL=((2.931,.134,2.7),(3.39,.171,2.3),25.),
    aboveR=((2.931,-.134,2.7),(3.39,-.171,2.3),25.),
    lower=((2.989,0,2.568),(3.39,0,2.318),73.))
c.views.LOOKS.update(left=(-1,-34,63),right=(1,-34,63),pilot=(0,-24,70),low=(0,-24,68),high=(0,-36,69),
                     cornerL=(24,-37,38),cornerR=(-24,-37,38))
offsets=dict(left=(0,.067,.012),right=(0,-.067,.012),low=(0,0,-.052),high=(0,0,.047))
env=[n.inputs[1]for n in c.haze.node_tree.nodes if n.type=='BACKGROUND']
env.extend(n.inputs[1]for m in bpy.data.materials if m.name.startswith('Review · ')and m.use_nodes
        for n in m.node_tree.nodes if n.type=='EMISSION')
levels=[v.default_value for v in env]
def light(k):
    c.light(True,False)
    gain=.207 if k.endswith('Dim')else 1.
    for n,(power,_)in c.lights.items():s.objects[n].data.energy=power*gain
    for port,base in zip(env,levels):port.default_value=base*gain
    if k.endswith('Sun'):
        sg=-1. if 'star' in k else 1.
        c.sun.rotation_euler=Vector((.49,-sg*.76,-1.)).to_track_quat('-Z','Y').to_euler()
        c.sun.data.energy=4.35
        c.sun.data.angle=math.radians(6)
    return dict(base=gain,sun=c.sun.data.energy)
for k in jobs:
    frame=1 if k in fit.crops or k=='deck' else 73 if k=='open'else 373
    frame=dict(start=1,retract=289,landing=601,rest=673).get(k,frame)
    s.frame_set(frame)
    dest=out/f'{k}-{frame:04d}.png'
    assert not dest.exists(),dest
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
    if k in fit.crops:
        ref,(x,y,w,h)=fit.crops[k]
        q,method=fit.solve(ref)
        img,native=fit.references[ref][:2]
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
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    record=dict(source=c.info['sha256'],image=sha(dest),lens=k,frame=frame,light=illum,
        samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],projection=d.type,
        transform=[list(row)for row in mat],lens_mm=d.lens,shift=[d.shift_x,d.shift_y],
        capture=sha(__file__),calibration=sha(fit.__file__),base=sha(c.__file__),eyes=sha(c.views.__file__),**meta)
    dest.with_suffix('.json').write_text(json.dumps(record,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
