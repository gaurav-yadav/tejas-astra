"""Registered pilot, upper-angle and close inspection cameras for r23/r24.
The three source-based framings use the recorded 21 transforms and focal lengths.
Do not move the cockpit or hide parts. Temporary lights only in the render job.
"""
import sys,math,json,bpy
from pathlib import Path
from mathutils import Vector,Matrix
i=sys.argv.index('--')+4
jobs=sys.argv[i:]
sys.argv[i:]=['panel:373']
sys.path.insert(0,str(Path('production/flight/motion').resolve()))
import capture as c
from capture import s,r,root,cam,sha,out
r.use_persistent_data=False
source=Path('production/evidence/mac-visual-r21/captures.json')
poses=json.loads(source.read_text())['images']
directions=dict(forward=(0,-17,92),low=(0,-20,73),high=(0,-33,66),wide=(0,-22,78),
                left=(-5.5,-31,64),right=(5.5,-31,64),pilot=(0,-18,65))
c.views.LOOKS.update(directions)
offsets=dict(left=(0,.058,.017),right=(0,-.058,.017),high=(0,0,.048),low=(0,0,-.054))
subdued=[n.inputs[1]for n in c.haze.node_tree.nodes if n.type=='BACKGROUND']
subdued.extend(n.inputs[1]for m in bpy.data.materials if m.name.startswith('Review · ')and m.use_nodes
        for n in m.node_tree.nodes if n.type=='EMISSION')
levels=[v.default_value for v in subdued]
def light(k):
    c.light(True,False)
    gain=.205 if k=='dark'else 1.
    for n,(power,_)in c.lights.items():s.objects[n].data.energy=power*gain
    for port,base in zip(subdued,levels):port.default_value=base*gain
    if k.startswith('sweep'):
        sg=1 if k.endswith('L')else -1
        c.sun.rotation_euler=Vector((.40,-sg*.76,-1.23)).to_track_quat('-Z','Y').to_euler()
        c.sun.data.energy=3.85
        c.sun.data.angle=math.radians(6)
    return dict(base=gain,key=c.sun.data.energy,side=k[-1]if k.startswith('sweep')else '')
for k in jobs:
    frame=1 if k in ('A3','A2','front','deck','externalL','externalR')else 73 if k.startswith('open')else 373
    s.frame_set(frame)
    dest=out/f'{k}-{frame:04d}.png'
    meta={}
    s.camera=cam
    d=cam.data
    d.type='PERSP'
    d.sensor_fit='HORIZONTAL'
    d.sensor_width=36
    d.shift_x=d.shift_y=0
    r.resolution_x=c.width
    r.resolution_y=c.width*9//16
    illumination=light(k)
    if k in ('A3','A2','front'):
        pose=poses['views/21-'+k+'-0001.webp']
        cam.matrix_local=Matrix(pose['transform'])
        d.lens=pose['lens_mm']
        d.shift_x,d.shift_y=pose.get('shift',[0.,0.])
        w,h=pose['size']
        r.resolution_y=2*round(c.width*h/w/2)
        assert sha(Path('References')/pose['photo'])==pose['photo_digest']
        meta=dict(photo=pose['photo'],photo_digest=pose['photo_digest'],crop=pose['crop'],previous=sha(source))
    elif k in ('shoulderL','shoulderR','returnL','returnR','upper'):
        sg=1 if k.endswith('L') else -1
        eye,centre,hfov=((3.08,sg*.096,2.609),(3.465,sg*.202,2.501),33) if k.startswith('shoulder') else (
                       ((3.129,sg*.217,2.526),(3.416,sg*.24,2.469),33) if k.startswith('return')else
                       ((2.975,0,2.725),(3.471,0,2.523),61))
        cam.location=eye
        cam.rotation_euler=(Vector(centre)-cam.location).to_track_quat('-Z','Y').to_euler()
        d.lens=18/math.tan(math.radians(hfov*.5))
    elif k in ('deck','externalL','externalR','openL','openR'):
        c.light(False,False)
        illumination=dict(outer=True)
        view='deck'if k=='deck'else 'ext-'+k[-1]
        c.views.aim(cam,view)
        w,h=c.views.ORTHO[view][-2:]
        r.resolution_y=2*round(c.width*h/w/2)
    else:
        view='panel' if k=='dark' else 'pilot' if k in ('sweepL','sweepR','openEye')else k
        c.views.aim(cam,view)
        cam.location=Vector(c.views.EYE)+Vector(offsets.get(view,(0.,0.,0.)))
    bpy.context.view_layer.update()
    mat=root.matrix_world.inverted()@cam.matrix_world
    if k in ('A3','A2','front'):
        assert max(abs(a-b)for m,l in zip(mat,pose['transform'])for a,b in zip(m,l))<.00001
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    record=dict(source=c.info['sha256'],image=sha(dest),lens=k,frame=frame,light=illumination,
        samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],projection=d.type,
        transform=[list(row)for row in mat],lens_mm=d.lens if d.type=='PERSP'else None,
        shift=[d.shift_x,d.shift_y],span=d.ortho_scale if d.type=='ORTHO'else None,
        capture=sha(__file__),base=sha(c.__file__),eyes=sha(c.views.__file__),**meta)
    dest.with_suffix('.json').write_text(json.dumps(record,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
