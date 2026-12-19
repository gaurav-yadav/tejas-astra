"""Reuse the exact world matrices from the previous brake and runway inspection.
The photograph is never a background or texture. The saved camera is untouched.
Run on 15 or a candidate 16 with -- tag 1024 7 M P V R L A B .
"""
from pathlib import Path
import sys,json
from mathutils import Matrix,Vector
import bpy
idx=sys.argv.index('--')+4
jobs=sys.argv[idx:]
sys.argv[idx:]=['plateR:1']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import r,s,root,cam,sha
r.use_persistent_data=False
path=Path('production/evidence/mac-visual-r10/v10')
ref=Path('References')
files={
    'M':('day-detailM@337','detailM@337',337,'Finish-19/MoD-LA5018-first.jpg',[2825,1150,507,394]),
    'P':('day-detailM@337','detailP@337',337,'Finish-19e/MoD-LA5020.jpg',[1574,1526,455,410]),
    'V':('day-detailM@337','detailV',1,'AviationWall/AW_00-39.jpg',[1550,604,900,560]),
    'R':('day-sunCropR','sunCropR',1,'Finish-19f/AFP-LA5021.jpg',[220,1440,960,648]),
    'L':('day-cropR','cropL',1,'Finish-19f/LA5021-port.jpg',[824,211,288,194]),
    'A':('day-pass18','pass19',601,'Airbrakes-19/Ankit-19.400.png',[149,1017,646,252]),
    'B':('day-pass18','pass21',601,'Airbrakes-19/Ankit-21.400.png',[78,972,592,277])}
for k in jobs:
    record,orig,f,local,crop=files[k]
    source=path/(record+'.json')
    data=json.loads(source.read_text())['photos'][orig+'-day.png']
    assert data['sha256']==sha(path/(orig+'-day.png'))
    prev=data['recipe']
    assert prev['type']=='ORTHO'
    s.frame_set(f)
    assert prev['frame']==f or (f==601 and prev['frame']==1 and abs(root.matrix_world.translation.z+.086)<1.e-6)
    c.light(False,False)
    s.camera=cam
    cam.data.type='ORTHO';cam.data.ortho_scale=prev['span']
    cam.data.shift_x,cam.data.shift_y=prev['shift']
    cam.matrix_world=Matrix(prev['transform'])
    bpy.context.view_layer.update()
    assert max(abs(a-b) for u,v in zip(cam.matrix_world,prev['transform'])for a,b in zip(u,v))<1.e-5
    r.resolution_x,r.resolution_y=prev['resolution']
    dest=c.out/f'{k}-{f:04d}.png'
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    meta=dict(lens=k,frame=f,size=list(prev['resolution']),light='day',source=c.info['sha256'],
              samples=s.cycles.samples,transform=[list(row)for row in cam.matrix_world],
              span=cam.data.ortho_scale,shift=list(prev['shift']),capture=sha(__file__),
              base=sha(c.__file__),image=sha(dest),origin=str(source),registration=sha(source),
              prior_view=orig,photo=local,photo_digest=sha(ref/local),crop=crop)
    dest.with_suffix('.json').write_text(json.dumps(meta,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
