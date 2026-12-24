"""Extra cameras for close checks of the opening rim, brake well and line junction.
Only on an isolated saved copy in background Blender.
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
import fabric,tail
views={
    'lineL':((-6.47,.02,2.57),(-.86,.665,.063),1.65,601,1.7),
    'lineBack':((-6.42,0.,2.68),(-1,.08,.132),1.10,601,1.57),
    'bedL':((-4.72,.43,2.453),(-.206,1,.186),1.64,601,1.69),
    'bedR':((-4.72,-.43,2.453),(-.206,-1,.186),1.64,601,1.69)
}
for f in (25,49,73):
    for side,y in (('R',-1),('L',1)):
        views[f'glass{side}-{f}']=((2.81,0,2.731),(.61,y,.26),4.28,f,1.706)
    views[f'hinge-{f}']=((2.804,-.466,2.354),(.173,-1,-.539),2.162,f,2.29)
for k in jobs or list(views):
    start=time.time()
    p=out/(k+'.png')
    t,eye,w,f,aspect=views[k]
    s.frame_set(f)
    rig.extra.exclude=True
    cloth=k.startswith('line') and 'Exterior study' in s
    if 'Exterior study' in s:
        tail.set_open(cloth)
        fabric.set_visible(cloth)
    ground.hide_render=True
    light(eye,False,False,True)
    d.lens=185
    cam.matrix_basis=pose(t,eye,w*d.lens/36,0)
    if k.startswith('hinge'):
        sun.matrix_basis=pose((0,0,0),(.07,-1,-.415),9)
        sun.data.angle=.235
        sun.data.energy=2.42
        bounce.matrix_basis=pose((0,0,0),(.45,-.75,.46),9)
        bounce.data.energy=1.34
    r.resolution_x=int(rig.width)
    r.resolution_y=round(int(rig.width)/aspect)
    layer.update()
    data=dict(shot=k,model=source.relative_to(E).as_posix(),source=digest,frame=f,paired=False,
              pose=[list(a) for a in cam.matrix_basis],span=w,lens=d.lens,pixels=[r.resolution_x,r.resolution_y],
              samples=int(rig.ns),eye=eye,sun=[list(a) for a in sun.matrix_basis],
              bounce=[list(a) for a in bounce.matrix_basis],world=rig.w['Background'].inputs[1].default_value,
              key=sun.data.energy,fill=bounce.data.energy,apron=False,cloth=cloth,open_cap=cloth,script=sha(Path(__file__)),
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
