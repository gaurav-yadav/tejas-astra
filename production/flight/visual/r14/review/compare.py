"""Pose comparisons for the visual gear review. Run on selected 14 only, -- tag width samples all ."""
from pathlib import Path
import sys,json
import bpy
import numpy as np
from mathutils import Vector,Matrix

sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd()/'production/flight/motion')]
import landmarks as lm
start=sys.argv.index('--')+4
todo=sys.argv[start:]
sys.argv[start:]=['sideR:241']
import capture as c
from capture import root,s,r,cam,sha
assert c.info['revision']=='mac-visual-r14'
r.use_persistent_data=False
cam.data.sensor_fit='HORIZONTAL'
cam.data.type='ORTHO'
c.light(False,False)
for k in (lm.frames if todo==['all'] else todo):
    item=lm.frames[k]
    pose=item['pose']
    s.frame_set(pose)
    s.camera=cam
    basis,goal,span=lm.solve(item)
    cam.location=Vector(goal)+35*Vector(basis[-1])
    cam.rotation_euler=Matrix(basis).transposed().to_euler()
    cam.data.ortho_scale=span
    w,h=item['layout']
    r.resolution_y=round(c.width*h/w)
    bpy.context.view_layer.update()
    t=root.matrix_world.inverted()
    tyres=[(t@s.objects['CTRL_TJ_'+n].matrix_world).translation[:] for n in
                   ('MainWheel_L','MainWheel_R','FrontWheel_L','FrontWheel_R')]
    projected=lm.project(item,[*tyres[:2],np.mean(tyres[2:],axis=0)])
    fixed=lm.project(item,lm.points)
    path=c.out/f'{k}-{pose:04d}.png'
    assert not path.exists()
    r.filepath=str(path);bpy.ops.render.render(write_still=True)
    report=dict(lens=k,frame=pose,source=c.info['sha256'],image=sha(path),fit=item,span=span,
         size=[r.resolution_x,r.resolution_y],samples=s.cycles.samples,
         model_fixed=fixed.round(2).tolist(),model_wheels=projected.round(2).tolist(),
         offset=(fixed[:len(item['anchors'])]-item['anchors']).round(2).tolist(),
         transform=[list(row)for row in t@cam.matrix_world],
         scripts={Path(f).name:sha(f)for f in [__file__,lm.__file__,c.__file__]})
    path.with_suffix('.json').write_text(json.dumps(report,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
