"""Render the 2017 comparison through the whole installed cockpit.
No parts are hidden for this camera. Use -- close21 1280 9 front .
"""
from pathlib import Path
import sys,json
import bpy
import numpy as np
from mathutils import Matrix
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path('production/flight/motion').resolve())]
from fitpanel import match,frame
import fitpanel
i=sys.argv.index('--')+4
assert sys.argv[i:]==['front']
sys.argv[i:]=['wheel:145']
import capture as c
from capture import cam,s,r,root,sha
r.use_persistent_data=False
c.light(True,False)
s.frame_set(1)
s.camera=cam
parts={}
for part in ('Standby_L','WindowStrip_R','KeypadHousing','Display_left','Display_right','GripCap'):
    o=s.objects['SM_TJ_In_'+part]
    m=root.matrix_world.inverted()@o.matrix_world
    parts[part]=np.array([m@v.co for v in o.data.vertices])
q,method=match(parts)
cam.location=q[:3]
cam.rotation_euler=Matrix(frame(q).tolist()).to_euler()
d=cam.data
d.type='PERSP'
d.sensor_fit='HORIZONTAL'
d.sensor_width=36
d.lens=36*q[-1]/1280
d.shift_x=d.shift_y=0.
assert r.resolution_x==1280
r.resolution_y=540
bpy.context.view_layer.update()
dst=c.out/'front-0001.png'
r.filepath=str(dst)
bpy.ops.render.render(write_still=True)
ref='Cockpit-19/Frontlines-03m26s.png'
item=dict(lens='front',frame=1,source=c.info['sha256'],image=sha(dst),samples=s.cycles.samples,
    size=[r.resolution_x,r.resolution_y],method=method,capture=sha(__file__),fit=sha(fitpanel.__file__),
    projection=d.type,lens_mm=d.lens,transform=[list(t)for t in root.matrix_world.inverted()@cam.matrix_world],
    base=sha(c.__file__),crop=[0,90,1280,540],photo=ref,photo_digest=sha(Path('References')/ref))
dst.with_suffix('.json').write_text(json.dumps(item,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
