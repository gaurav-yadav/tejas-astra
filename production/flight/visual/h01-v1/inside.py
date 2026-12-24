"""Extra wheel-well inspection views requested by the independent reviewer.
Read-only in Blender. Compare identical cameras with a near-camera light.
"""
import sys,time,json
from pathlib import Path
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
i=sys.argv.index('--')+4
jobs=sys.argv[i:]
sys.argv=sys.argv[:i]
import photos as rig
from photos import layer, s, r, pose, sun, bounce, light, ground, cam, d, sha, source, digest, out, E
views={}
for side, y in (('L',1),('R',-1)):
    views['bay'+side]=((-1.309,.416*y,1.72),(.048,.173*y,-1),2.51,273,1.71)
    views['corner'+side]=((-1.342,.452*y,1.38),(-.22,-.32*y,-1),1.935,319,1.83)
views['centres']=((-1.334,0,1.545),(0,0,-1),2.705,277,1.32)
views['joins']=((-1.41,0,1.44),(0,0,-1),2.56,337,1.29)
for k in jobs or list(views):
    start=time.time()
    p=out/(k+'.png')
    t,eye,w,f,aspect=views[k]
    s.frame_set(f)
    rig.extra.exclude=True
    ground.hide_render=True
    light(eye,False,False,True)
    # The main light is nearly coaxial with the camera to expose depth.
    # The material remains the actual candidate finish.
    d.lens=200
    cam.matrix_basis=pose(t,eye,w*d.lens/36,0)
    sun.matrix_basis=pose((0,0,0),eye,9)
    sun.data.angle=.155
    sun.data.energy=3.12
    bounce.matrix_basis=pose((0,0,0),(-.50,.26,-1),9)
    bounce.data.energy=1.05
    r.resolution_x=int(rig.width)
    r.resolution_y=round(int(rig.width)/aspect)
    layer.update()
    data=dict(shot=k,model=source.relative_to(E).as_posix(),source=digest,frame=f,paired=False,
              pose=[list(a) for a in cam.matrix_basis],span=w,lens=d.lens,pixels=[r.resolution_x,r.resolution_y],
              samples=int(rig.ns),eye=eye,sun=[list(a) for a in sun.matrix_basis],
              bounce=[list(a) for a in bounce.matrix_basis],world=rig.w['Background'].inputs[1].default_value,
              key=sun.data.energy,fill=bounce.data.energy,apron=False,script=sha(Path(__file__)),
              studio=sha(C/'photos.py'),blender=rig.bpy.app.version_string)
    report=p.with_suffix('.json')
    if p.exists() or report.exists():
        old=json.loads(report.read_text())
        if all(old.get(k)==v for k,v in json.loads(json.dumps(data)).items()) and sha(p)==old['image']:continue
        raise FileExistsError(p)
    r.filepath=str(p)
    rig.bpy.ops.render.render(write_still=True)
    data.update(seconds=round(time.time()-start,3),image=sha(p))
    report.write_text(json.dumps(data,indent=1)+'\n')
    print('CAPTURED',k,rig.width,data['seconds'],flush=True)
assert sha(source)==digest
