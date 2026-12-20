"""Trace the two narrow marks beside the lower lip. Use the actual
surface hit, with a second light direction for the same camera.
Run on both revisions with -- trace 640 8 R L. No scene writes.
"""
from pathlib import Path
from types import ModuleType
from mathutils import Vector as V
import sys,json,bpy,math
setup=Path('production/flight/motion/capture.py')
c=ModuleType('capture')
c.__file__=str(setup)
exec(compile(setup.read_text().split('\nfor job in jobs:')[0],str(setup),'exec'),c.__dict__)
s,root,r,cam,sha=c.s,c.root,c.r,c.cam,c.sha
assert bpy.app.background and c.info['revision'] in tuple(f'mac-visual-r{i}'for i in range(38,50))
r.resolution_y=c.width*3//4
s.camera=cam
cam.data.type='ORTHO'
cam.data.sensor_fit='HORIZONTAL'
cam.data.ortho_scale=.534
def trace(key):
    sign=1 if key=='L'else -1
    direction=V((.976,sign*.41,-.33)).normalized()
    focus=V((1.96,sign*.69,1.480))
    cam.location=focus+direction*35
    cam.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
    c.light(False,False)
    s.frame_set(1)
    bpy.context.view_layer.update()
    mat=cam.matrix_world.copy()
    basis=mat.to_3x3()
    forward=(basis@V((0,0,-1))).normalized()
    dg=bpy.context.evaluated_depsgraph_get()
    step=2
    w,h=c.width,r.resolution_y
    names={}
    rows=[]
    span=cam.data.ortho_scale
    # The orthographic rays begin 1.8 units in front of the region.
    # The distant, hidden review ground intersects a ray starting at
    # the camera below the aircraft. Verify only the local silhouette.
    for j in range(0,h,step):
        row=[]
        for i in range(0,w,step):
            origin=mat@V(((i+.5*step-w*.5)*span/w,(h*.5-j-.5*step)*span/w,0))
            origin+=forward*33.2
            ok,p,no,idx,obj,_=s.ray_cast(dg,origin,forward)
            # Differentiate a recessed hit from seeing straight through.
            name='outside'if not ok or (p-root.matrix_world@focus).length>1.2 else obj.name
            code=names.setdefault(name,len(names))
            row.append(code)
        rows.append(row)
    assert 'SM_TJ_ShoulderWeb_'+key in names and 'SM_TJ_Lip_'+key in names
    results=dict(start_from_focus=1.8,source=c.info['sha256'],script=sha(__file__),base=sha(setup),side=key,step=step,
            frame=1,span=span,focus=list(focus),direction=list(direction),size=[w,h],samples=s.cycles.samples,
            matrix=[list(r) for r in root.matrix_world.inverted()@mat],names=list(names),rows=rows,images={})
    assert sha(c.source)==c.info['sha256']
    for gain,style,light in [(4.,'high',(-.7,-sign*.29,-.95)),(2.9,'low',(-.1,-sign*.85,.63))]:
        c.light(False,True)
        c.sun.rotation_euler=V(light).to_track_quat('-Z','Y').to_euler()
        c.sun.data.energy=gain
        c.sun.data.angle=math.radians(8.)
        pic=c.out/f'{key}-{style}.png'
        r.filepath=str(pic)
        bpy.ops.render.render(write_still=True)
        results['images'][style]=dict(image=sha(pic),gain=gain,light=list(light))
    (c.out/(key+'.json')).write_text(json.dumps(results,separators=(',',':'))+'\n')
    print(key,list(names),flush=True)
for key in c.jobs:trace(key)
assert sha(c.source)==c.info['sha256']
