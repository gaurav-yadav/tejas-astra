"""Two tighter crops of fixed-camera runway matches from visual 10.
The source lenses stay in world space. The camera does not follow the revised edge.
"""
from pathlib import Path
import sys,json
from mathutils import Matrix
import bpy
idx=sys.argv.index('--')+4
jobs=sys.argv[idx:]
sys.argv[idx:]=['broadL:1']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
from capture import r,s,root,cam,sha
r.use_persistent_data=False
path=Path('production/evidence/mac-visual-r10/v10')
record=path/'day-runR@1.json'
prior=json.loads(record.read_text())['photos']
fit=Path('production/evidence/mac-visual-r08/near/registration.json')
lenses=json.loads(fit.read_text())['views']
for side in jobs:
    key='run'+side
    native=key+'@1-day.png'
    view=prior[native]
    assert view['sha256']==sha(path/native)
    r0=view['recipe']
    assert r0['type']=='ORTHO'
    s.frame_set(1);c.light(False,False)
    s.camera=cam
    cam.matrix_world=Matrix(r0['transform'])
    cam.data.type='ORTHO'
    x,y,w,h=lenses[key]['crop_xywh']
    crop=(280,1090,1040,806)if side=='R'else(812,106,382,296)
    u,v,a,b=crop
    cam.data.ortho_scale=r0['span']*a/w
    cam.data.shift_x=(r0['shift'][0]*w+u+a*.5-x-w*.5)/a
    cam.data.shift_y=(r0['shift'][1]*w+y+h*.5-v-b*.5)/a
    r.resolution_x=c.width
    r.resolution_y=2*round(c.width*b/a/2)
    bpy.context.view_layer.update()
    dest=c.out/f'fin{side}-0001.png'
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    ref='Finish-19f/'+lenses[key]['file']
    info=dict(lens='fin'+side,frame=1,source=c.info['sha256'],image=sha(dest),
        samples=s.cycles.samples,transform=[list(row)for row in cam.matrix_world],
        span=cam.data.ortho_scale,shift=[cam.data.shift_x,cam.data.shift_y],
        size=[r.resolution_x,r.resolution_y],capture=sha(__file__),base=sha(c.__file__),
        origin=str(record),registration=sha(record),fit=sha(fit),prior_view=native,photo=ref,
        photo_digest=sha(Path('References')/ref),crop=crop)
    dest.with_suffix('.json').write_text(json.dumps(info,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
