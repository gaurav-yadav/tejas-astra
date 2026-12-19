"""Use the existing aircraft-relative side, bank and raised camera estimates.
Tighten around the canopy, retaining the full-aircraft fit. Do not solve the
camera from the feature being compared.
"""
from pathlib import Path
import bpy,sys,json
from mathutils import Matrix,Vector
idx=sys.argv.index('--')+4
jobs=sys.argv[idx:]
sys.argv[idx:]=['glassR:1']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import r,s,root,out,cam,sha
r.use_persistent_data=False
base=Path('production/evidence')
source10=base/'mac-visual-r10/v10'
source12=base/'mac-visual-r12'
views={
 'M':('bank','bank',(0,0,4000,2668),(1050,972,800,480),'Finish-19/MoD-LA5018-first.jpg'),
 'R':('runR@1','runR@1',(0,1020,4095,1620),(2330,1460,846,500),'Finish-19f/AFP-LA5021.jpg'),
 'L':('runR@1','runL@1',(0,120,1200,414),(255,180,300,170),'Finish-19f/LA5021-port.jpg')}
for job in jobs:
    k,frames=job.split(':')
    for token in frames.split(','):
        f=int(token)
        s.frame_set(f)
        c.light(False,False)
        s.camera=cam
        d=cam.data
        d.type='ORTHO'
        d.sensor_fit='HORIZONTAL';d.shift_x=d.shift_y=0
        ref=None;original=None;src=None;crop=None
        if k in views:
            report,orig,prior,crop,ref=views[k]
            src=source10/('day-'+report+'.json')
            item=json.loads(src.read_text())['photos'][orig+'-day.png']
            assert sha(source10/(orig+'-day.png'))==item['sha256']
            prev=item['recipe']
            assert prev['frame']==f and prev['type']=='ORTHO'
            cam.matrix_world=Matrix(prev['transform'])
            x,y,w,h=prior
            u,v,a,b=crop
            d.ortho_scale=prev['span']*a/w
            d.shift_x=(prev['shift'][0]*w+u+a*.5-x-w*.5)/a
            d.shift_y=(prev['shift'][1]*w+y+h*.5-v-b*.5)/a
            w,h=a,b
            original=orig
        elif k in ('B','A','openPort'):
            src=source12/'captures.json'
            original={'B':'bengaluru73','A':'A73','openPort':'B73'}[k]
            prior=json.loads(src.read_text())['pairs'][original]['r12']
            cam.matrix_world=root.matrix_world@Matrix(prior['camera'])
            if k=='B':
                ref='Cockpit-19/Bengaluru-2021-open.jpg'
                x,y,w,h=106,255,1024,822
                crop=(201,509,546,431)
                u,v,a,b=crop
                import math
                d.type='PERSP'
                d.lens=18/math.tan(math.radians(prior['hfov'])/2)*w/a
                d.shift_x=(prior['shift'][0]*w+u+a*.5-x-w*.5)/a
                d.shift_y=(prior['shift'][1]*w+y+h*.5-v-b*.5)/a
            else:
                ref='Motion-19/'+('LA5014_343.40.png'if k=='A'else'LA5015_096.40.png')
                crop=(153,84,690,357) if k=='A'else (242,105,718,390)
                u,v,a,b=crop
                d.ortho_scale=a/prior['fit'][3]
                d.shift_x=(u+a*.5-640)/a;d.shift_y=(360-v-b*.5)/a
            w,h=a,b
        else:
            angles={
                'over':((.083,-.06,1),(2.890,0,2.651),1.95),
                'highR':((.55,-1,.53),(2.922,-.1,2.68),2.73),
                'highL':((.55,1,.53),(2.922,.1,2.68),2.73),
                'sideR':((.11,-1,.032),(2.966,0,2.675),2.65),
                'sideL':((.11,1,.032),(2.966,0,2.675),2.65),
                'aboveR':((.717,-1,.077),(2.908,-.612,2.77),1.85),
                'across':((.917,-1,.043),(2.995,-.640,2.767),1.66),
                'back':((-1,-.64,.36),(2.72,-.43,2.654),2.192),
                'front':((1,.12,.132),(2.993,-.284,2.729),2.54)}
            origin,look,span=angles[k]
            h,w=9,16
            eye=Vector(origin).normalized()
            cam.location=root.matrix_world@Vector(look)+eye*34
            cam.rotation_euler=eye.to_track_quat('Z','Y').to_euler()
            d.ortho_scale=span
        r.resolution_x=c.width
        r.resolution_y=2*round(c.width*h/w/2)
        bpy.context.view_layer.update()
        path=out/f'{k}-{f:04d}.png'
        r.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        m=dict(lens=k,frame=f,source=c.info['sha256'],image=sha(path),samples=s.cycles.samples,
             size=[r.resolution_x,r.resolution_y],projection=d.type,span=d.ortho_scale if d.type=='ORTHO'else None,
             lens_mm=d.lens if d.type=='PERSP'else None,shift=[d.shift_x,d.shift_y],
             transform=[list(row)for row in root.matrix_world.inverted()@cam.matrix_world],
             camera_world=[list(row)for row in cam.matrix_world],capture=sha(__file__),base=sha(c.__file__),
             prior=original,prior_digest=sha(src)if src else None,photo=ref,crop=crop,
             photo_digest=sha(Path('References')/ref)if ref else None)
        path.with_suffix('.json').write_text(json.dumps(m,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
