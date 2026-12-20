"""Extend the existing profile matches out to the whole source picture.
The registration lives on a 1010 pixel wide grid. Zoom out around the
recorded crop and shift the centre along the same right and up axes.
"""
from pathlib import Path
from types import ModuleType
from mathutils import Vector as V,Matrix
import sys,math,json,bpy
setup=Path('production/flight/motion/capture.py')
c=ModuleType('capture')
c.__file__=str(setup)
exec(compile(setup.read_text().split('\nfor job in jobs:')[0],str(setup),'exec'),c.__dict__)
s,r,cam,sha,root=c.s,c.r,c.cam,c.sha,c.root
assert bpy.app.background and c.info['revision'] in ('mac-visual-r38','mac-visual-r39')
source=Path('production/evidence/P5-r04/registration.json')
poses=json.loads(source.read_text())['views']
for key in c.jobs:
    assert key in ('v07','v08')
    f=1
    s.frame_set(f)
    c.tanks.exclude=False
    c.light(False,False)
    c.sun.data.energy=0
    s.camera=cam
    cam.data.type='ORTHO'
    cam.data.shift_x=cam.data.shift_y=0.
    cam.data.sensor_fit='HORIZONTAL'
    p=poses[key]
    a,b=V(p['right']).normalized(),V(p['up']).normalized()
    w=a.cross(b).normalized()
    x,y,u,v=p['crop']
    scale=p['scale']
    assert abs((u-x)/scale-p['span'])<1.e-5 and p['pixel_grid_width']==1010
    dx=(1010.-x-u)*.5/scale
    dy=(y+v-1010.*9/16)*.5/scale
    cam.location=V(p['target'])+w*35+a*dx+b*dy
    cam.rotation_euler=Matrix((a,b,w)).transposed().to_euler()
    cam.data.ortho_scale=1010./scale
    grad=c.studio.node_tree.nodes['Studio falloff'].color_ramp.elements
    grad[0].color=(.417,.612,.83,1)
    grad[1].color=(.094,.185,.294,1)
    s.objects['Key'].data.energy=980
    s.objects['Fill'].data.energy=569
    s.objects['Review • rim'].data.energy=311
    c.studio.node_tree.nodes['Background'].inputs[1].default_value=.64
    bpy.context.view_layer.update()
    path=c.out/f'{key}-full-{f:04d}.png'
    r.resolution_x,r.resolution_y=c.width,c.width*9//16
    region=[round(t*3840/1010)for t in (x,y,u-x,v-y)]
    item=c.out.parent/'shoulder'/f'{key}-{f:04d}.json'
    crop=json.loads(item.read_text())
    base=Matrix(crop['relative'])
    T=root.matrix_world.inverted()@cam.matrix_world
    assert crop['registration']==sha(source) and crop['source']==c.info['sha256']
    assert crop['script']==sha(Path(__file__).with_name('plates.py'))
    assert (T.translation-base.translation-a*dx-b*dy).length<.0001
    assert max((r1-r2).length for r1,r2 in zip(T.to_3x3(),base.to_3x3()))<1.e-6
    d=dict(source=c.info['sha256'],lens=key,frame=f,samples=s.cycles.samples,crop=region,
        projection=cam.data.type,size=[r.resolution_x,r.resolution_y],tanks=True,relative=[list(v)for v in T],
        span=cam.data.ortho_scale,light='studio',script=sha(__file__),setup=sha(c.__file__),
        registration=sha(source),detail=crop['image'])
    if path.with_suffix('.json').exists():
        assert json.loads(path.with_suffix('.json').read_text())==dict(d,image=sha(path))
        continue
    r.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    d['image']=sha(path)
    path.with_suffix('.json').write_text(json.dumps(d,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
