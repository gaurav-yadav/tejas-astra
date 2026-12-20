"""Cockpit rear deck. Reuse solved stationary lenses from 12 and add
straight, three-quarter, high and low checks. Capture real glazing.
"""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector, Matrix
here=Path(__file__).resolve().parent
idx=sys.argv.index('--')+4
jobs=sys.argv[idx:]
sys.argv[idx:]=['glassL:73']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import root,r,cam,s,out,sha
r.use_persistent_data=False
record=Path('production/evidence/mac-visual-r12/captures.json')
ref=json.loads(record.read_text())['pairs']
lenses={'openSeat':((.482,.698,.835),(2.852,.026,2.535),1.745,1632,1152),
        'high':((1,.237,.48),(2.454,0,2.628),.924,1560,1064),
        'cross':((1,.108,.16),(2.72,0,2.58),.712,1510,1030),
        'lower':((1,.653,.275),(2.88,.011,2.416),.897,1624,1312),
        'rimK':((.574,-1,-.084),(2.982,-.04,2.73),2.323,1692,1128),
        'glint':((.51,1,.81),(2.987,.03,2.568),2.772,1544,978),
        'sky':((-.34,-1,.222),(2.87,.026,2.697),2.45,1544,978)}
for sign,side in [(1,'L'),(-1,'R')]:
    lenses['flank'+side]=((.31,sign,.20),(2.676,0,2.666),1.32,1504,952)
    lenses['rear'+side]=((.802,sign,.274),(2.417,.123*sign,2.62),.818,1364,964)
    lenses['seat'+side]=((-.10,sign,.146),(2.677,0,2.658),1.078,1380,970)
poses={'b1':((3.308,-.388,2.702),(2.49,-.065,2.64),43,1640,1016),
       'arc':((2.89,-.308,2.81),(2.339,-.135,2.608),40,1464,1120)}
for job in jobs:
    raw,span=job.split(':')
    dim=raw.endswith('~')
    key=raw.rstrip('~')
    for fstr in span.split(','):
        f=int(fstr)
        s.frame_set(f)
        s.camera=cam
        c.light(False,False)
        if dim:
            c.sun.data.energy=0
            s.objects['Key'].data.energy=256
            s.objects['Fill'].data.energy=150
        d=cam.data
        d.sensor_fit='HORIZONTAL'
        d.shift_x=d.shift_y=0
        prior=key[:1] if key in ('Aft','Bft')else key
        src=None;box=None
        if prior+'73' in ref:
            a=ref[prior+'73']['r12']
            cam.matrix_world=root.matrix_world@Matrix(a['camera'])
            w,h=a['size']
            src=prior+'73'
            if 'hfov'in a:
                d.type='PERSP'
                d.lens=18/math.tan(math.radians(a['hfov'])/2)
                d.shift_x,d.shift_y=a['shift']
            else:
                d.type='ORTHO'
                d.ortho_scale=a['crop'][2]/a['fit'][3]
                if key in ('Aft','Bft'):
                    box=(610,202,416,300)if key=='Aft'else(740,191,490,350)
                    x,y,w,h=box
                    d.ortho_scale=w/a['fit'][3]
                    d.shift_x=(x+w*.5-640)/w
                    d.shift_y=(360-y-h*.5)/w
        elif key in poses:
            loc,goal,hfov,w,h=poses[key]
            cam.location=root.matrix_world@Vector(loc)
            cam.rotation_euler=(Vector(loc)-Vector(goal)).to_track_quat('Z','Y').to_euler()
            d.type='PERSP';d.lens=18/math.tan(math.radians(hfov)/2)
        else:
            back,goal,width,w,h=lenses[key]
            u=Vector(back).normalized()
            cam.location=root.matrix_world@Vector(goal)+u*25
            cam.rotation_euler=u.to_track_quat('Z','Y').to_euler()
            d.type='ORTHO';d.ortho_scale=width
        r.resolution_x=c.width
        r.resolution_y=2*round(c.width*h/w/2)
        bpy.context.view_layer.update()
        path=out/f"{key}{'Dim'if dim else ''}-{f:04d}.png"
        r.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        m=dict(lens=key,frame=f,dim=dim,source=c.info['sha256'],image=sha(path),
          samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],capture=sha(__file__),base=sha(c.__file__),
          prior=src,crop=box,prior_file=sha(record)if src else None,projection=d.type,
          span=d.ortho_scale if d.type=='ORTHO' else None,mm=d.lens if d.type=='PERSP'else None,
          shift=[d.shift_x,d.shift_y],transform=[list(row)for row in root.matrix_world.inverted()@cam.matrix_world])
        path.with_suffix('.json').write_text(json.dumps(m,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
