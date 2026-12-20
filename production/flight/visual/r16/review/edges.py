"""Render the real coverage mask with the colour image. Reuse the 10 fin and
wing close cameras. The combined tests override only the opened plate angles.
Camera probes never write the selected .blend.
"""
from pathlib import Path
import json,sys,math
import bpy
from mathutils import Vector,Matrix
idx=sys.argv.index('--')+4
jobs=sys.argv[idx:]
sys.argv[idx:]=['stern:349']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import cam,r,s,root,sha,out
ref=Path('production/evidence/mac-visual-r10/v10/day-edgeL@373.json')
data=json.loads(ref.read_text())['photos']
r.use_persistent_data=False
r.film_transparent=True
r.image_settings.color_mode='RGBA'
cam.data.type='ORTHO'
lenses={'back':((-1,0,.122),(-4.42,0,2.471),9.48),
        'upper':((-1,0,.519),(-4.71,0,2.512),9.46),
        'panel':((-1,0,.023),(-5.781,0,3.491),3.137)}
for side,v in [('L',1),('R',-1)]:
    lenses.update({'low'+side:((-1,.674*v,-.254),(-4.157,v*.59,2.551),8.41),
                   'aft'+side:((-1,v*.674,.322),(-4.39,v*.591,2.779),8.373),
                   'below'+side:((-.42,v*.084,-1),(-4.895,v*2.503,1.903),3.91),
                   'root'+side:((-1,v*.91,.061),(-4.905,v*1.06,2.249),2.64)})
for job in jobs:
    raw,span=job.split(':')
    key=raw.rstrip('+')
    for item in span.split(','):
        steps=list(map(int,item.split('-')))
        for f in range(steps[0],steps[-1]+1):
            s.frame_set(f)
            opened=raw.endswith('+')
            if opened:
                for side in 'LR':s.objects['SM_TJ_AirBrake_'+side].rotation_euler.x=math.radians(50)
                bpy.context.view_layer.update()
            angles={side:round(math.degrees(s.objects['SM_TJ_AirBrake_'+side].rotation_euler.x),2)for side in 'LR'}
            assert all(x==(50 if opened else 0)for x in angles.values()),angles
            s.camera=cam;c.light(False,False)
            r.resolution_x=c.width
            origin=None
            if key.startswith(('edge','rise')):
                seed=397 if key.startswith('rise')else 373
                origin=key+f'@{seed}-day.png'
                sample=data[origin]['recipe']
                cam.matrix_world=Matrix(sample['transform'])
                cam.data.ortho_scale=sample['span']
                w,h=sample['resolution'];r.resolution_y=2*round(c.width*h/w/2.)
                assert sample['shift']==[0.,0.]
            else:
                back,focus,width=lenses[key];u=Vector(back).normalized()
                cam.location=Vector(focus)+u*35
                cam.rotation_euler=u.to_track_quat('Z','Y').to_euler()
                cam.data.ortho_scale=width
                r.resolution_y=c.width*9//16
            bpy.context.view_layer.update()
            path=out/f"{raw.replace('+','Plus')}-{f:04d}.png"
            sidecar=path.with_suffix('.json')
            if sidecar.exists():
                old=json.loads(sidecar.read_text())
                assert old['source']==c.info['sha256'] and old['image']==sha(path) and old['capture']==sha(__file__)
                continue
            r.filepath=str(path)
            bpy.ops.render.render(write_still=True)
            m=dict(lens=key,frame=f,temporary_brakes=opened,angles=angles,source=c.info['sha256'],image=sha(path),
                samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],capture=sha(__file__),
                base=sha(c.__file__),inherited=origin,record=sha(ref) if origin else None,
                span=cam.data.ortho_scale,transform=[list(row)for row in root.matrix_world.inverted()@cam.matrix_world])
            sidecar.write_text(json.dumps(m,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
