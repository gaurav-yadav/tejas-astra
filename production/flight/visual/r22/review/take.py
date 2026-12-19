"""Isolated close-up lenses on the two real Blender studies. The three
photo crops have the same off-axis cameras before and after. No parts hidden.
-- hand 1056 7 F H1 B2 old left right lap seat
"""
import json,sys,math,bpy
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path('production/flight/motion').resolve())]
import gripfit
i=sys.argv.index('--')+4
todo=sys.argv[i:]
sys.argv[i:]=['panel:373']
import capture as c
from capture import s,r,cam,root,sha
r.use_persistent_data=False
bodies={
    'old':((2.986,.152,2.470),(3.235,-.001,2.304),42,1504,1056),
    'left':((3.045,.145,2.450),(3.222,0,2.319),30,1000,734),
    'right':((3.048,-.141,2.437),(3.222,0,2.319),30,1000,734),
    'close':((2.992,.018,2.446),(3.222,.001,2.321),28,1000,758)}
c.views.LOOKS.update(lookdown=(0,-41,86),seat=(0,-47,64))
def project_details(cam,registration):
    ob=s.objects['SM_TJ_In_ThumbRest']
    # Actual saved dot position. The other comparisons use common landmarks.
    world=sum((ob.matrix_world@v.co for v in ob.data.vertices[290:300]),Vector())/10
    hold=gripfit.points[:len(registration['base'])]
    pts=[world]+[root.matrix_world@Vector(k.tolist())for k in hold[1:]]
    pixels=[world_to_camera_view(s,cam,x)for x in pts]
    w,h=registration['crop'][2:]
    pix=[[round(v.x*w,2),round((1-v.y)*h,2)]for v in pixels]
    # Compensate for rounding the raster height to an even number of rows.
    check=[[v.x*w,h*.5+(.5-v.y)*w*r.resolution_y/r.resolution_x]for v in pixels]
    assert max(abs(a-b)for p,q in zip(check[1:],registration['base'][1:])for a,b in zip(p,q))<.035,(check,registration['base'])
    return pix
for key in todo:
    f=373 if key in ['seat','lookdown','lap']else 1
    s.frame_set(f)
    c.light(True,False)
    s.camera=cam
    d=cam.data
    d.type='PERSP'
    d.sensor_fit='HORIZONTAL'
    d.sensor_width=36
    d.shift_x=d.shift_y=0
    extra={}
    if key in gripfit.DATA:
        reg=gripfit.solve(key)
        cam.location=reg['position']
        cam.rotation_euler=Matrix(reg['orientation']).to_euler()
        x,y,w,h=reg['crop']
        _,_,_,distance,scale,u,v=reg['params']
        d.lens=36*distance*scale/w
        d.shift_x=(.5*w-u)/w
        d.shift_y=(v-.5*h)/w
        extra.update(reference=reg['file'],registration=reg,
            digest=sha(Path('References')/reg['file']),solver=sha(gripfit.__file__))
    elif key in bodies:
        cam.location,focus,angle,w,h=bodies[key]
        cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler()
        d.lens=18/math.tan(math.radians(angle)/2)
    else:
        assert key in ('seat','lookdown','lap')
        c.views.aim(cam,key)
        w,h=16,9
    r.resolution_x=c.width
    r.resolution_y=2*round(c.width*h/w/2)
    bpy.context.view_layer.update()
    if key in gripfit.DATA:extra.update(picks=project_details(cam,reg))
    path=c.out/f'{key}-{f:04d}.png'
    r.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    record=dict(source=c.info['sha256'],lens=key,frame=f,base=sha(c.__file__),capture=sha(__file__),
        image=sha(path),transform=[list(row)for row in root.matrix_world.inverted()@cam.matrix_world],
        size=[r.resolution_x,r.resolution_y],samples=s.cycles.samples,lens_mm=d.lens,shift=[d.shift_x,d.shift_y],**extra)
    path.with_suffix('.json').write_text(json.dumps(record,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
