"""Matched close photography. Run on r11 or r12 as -- tag pixels samples A:73 B:73 ...
One generic port control view is always captured with the same lighting.
"""
from pathlib import Path
import hashlib
import json
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector
from math import radians, cos, sin, tan
root_dir=Path.cwd()
sys.path[:0]=[str(Path(__file__).resolve().parent),str(root_dir/'production/flight/motion')]
import match
start=sys.argv.index('--')+4
jobs=sys.argv[start:]
sys.argv[start:]=['glassL:73']
import capture as c
from capture import cam, r, s, sha, info, out, root

# Re-use the two perspective approximations in visual/photograph.py.
legacy={'guide17':((8.804319,-2.651326,1.615876),153.268308,9.856663,-7.299827,29.202226,
                    (-.11811135,-.01380643),1392,972),
        'bengaluru':((7.224154,1.556010,2.078276),-157.103137,7.995264,2.289372,26.542034,
                    (-.07629032,.08788390),1536,1233)}
views={'A':(0,0,1280,720),'B':(0,0,1280,720),'C':(0,90,1040,728)}


def stage(lens):
    s.camera=cam
    c.light(False,False)
    d=cam.data
    d.sensor_fit='HORIZONTAL'
    d.shift_x=d.shift_y=0
    if lens in legacy:
        loc,yaw,pitch,roll,hfov,shift,w,h=legacy[lens]
        y,p=radians(yaw),radians(pitch)
        v=Vector((cos(y)*cos(p),sin(y)*cos(p),sin(p)))
        cam.location=loc
        cam.rotation_euler=(v.to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(roll))).to_euler()
        d.type='PERSP'
        d.lens=18/tan(radians(hfov)/2)
        d.shift_x,d.shift_y=shift
        opt=dict(kind='inherited perspective',hfov=hfov,shift=shift)
    else:
        fit=match.fit(lens)
        left,top,w,h=views[lens]
        scale,x,y=fit[3:]
        axes=match.basis(fit)
        u,v,eye=map(Vector,axes)
        goal=Vector(match.ANCHOR[0])+u*((left+w/2-x)/scale)+v*((y-h/2-top)/scale)
        d.type='ORTHO'
        d.ortho_scale=w/scale
        cam.rotation_euler=Matrix(axes).transposed().to_euler()
        cam.location=goal+35*eye
        opt=dict(kind='long lens estimate',fit=fit.tolist(),crop=views[lens])
    r.resolution_y=round(h*r.resolution_x/w)
    bpy.context.view_layer.update()
    return opt


for step in jobs:
    k,frames=step.split(':')
    for word in frames.split(','):
        nums=list(map(int,word.split('-')))
        for f in range(nums[0],nums[-1]+1):
            s.frame_set(f)
            opt=stage(k)
            dest=out/f'{k}-{f:04d}.png'
            record=dest.with_suffix('.json')
            if record.exists():
                prev=json.loads(record.read_text())
                assert prev['image']==sha(dest) and prev['source']==info['sha256']
                continue
            r.filepath=str(dest)
            bpy.ops.render.render(write_still=True)
            opt.update(frame=f,view=k,source=info['sha256'],image=sha(dest),samples=s.cycles.samples,
                       camera=[list(row) for row in root.matrix_world.inverted()@cam.matrix_world],
                       size=[r.resolution_x,r.resolution_y],
                       scripts={p.name:sha(p) for p in map(Path,[__file__,match.__file__,c.__file__])})
            record.write_text(json.dumps(opt,indent=1)+'\n')
