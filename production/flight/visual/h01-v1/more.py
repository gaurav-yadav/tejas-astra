"""Additional camera matches for the optional cloth, identity and climb.
Use the frozen photos.py studio and add these cameras in RAM only. The stills
do not introduce timeline events. Byte identity checks belong to gallery.py.
"""
import sys
from pathlib import Path
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
idx=sys.argv.index('--')+4
wanted=sys.argv[idx:]
sys.argv=sys.argv[:idx]
import photos as rig
import fabric,tail
from photos import pose, light, cam, layer, r, s, root, extra, ground, d, sha, source, digest, out, E
import json, time

views={
 # Target, eye, width, lens, ratio, roll, frame, tanks, spread fabric, ground
 'rollout': ((-5.8,0,2.55),(-.32,-1,.025),27.8,246,3.03,0,601,False,True,True),
 'rollL': ((-5.65,0,2.51),(-.46,1,.060),26.82,210,2.86,0,601,False,True,True),
 'fan': ((*fabric.VIEWS['0671'][:2],12.7,480,2.20,0,601,False,True,True)),
 'folds': ((*fabric.VIEWS['0481'][:2],9.72,420,1.94,0,601,False,True,True)),
 'cloth': ((-16.07,.00,2.86),(-1,.19,.079),5.31,146,1.31,-6,601,False,True,False),
 'line': ((-6.47,-.02,2.57),(-.86,-.665,.063),1.65,156,1.7,0,601,False,True,False),
 'tailR': ((-4.75,-.18,3.129),(-.085,-1,.12),5.29,318,1.49,0,601,False,False,False),
 'tailL': ((-4.75,.18,3.129),(-.085,1,.12),5.29,318,1.49,0,601,False,False,False),
 'paintR': ((2.84,-.468,2.12),(.062,-1,-.038),4.28,305,2.01,0,1,False,False,False),
 'paintL': ((2.84,.468,2.12),(.062,1,-.038),4.28,305,2.01,0,1,False,False,False),
 'edgeR': ((1.801,-.546,2.352),(.145,-1,.083),2.19,229,2.08,0,1,False,False,False),
 'edgeL': ((1.801,.546,2.352),(.145,1,.083),2.19,229,2.08,0,1,False,False,False),
 'cheek': ((4.162,.448,1.892),(.082,1,-.016),1.49,224,1.85,0,1,False,False,False),
 'closeR': ((2.642,-.082,.864),(-.11,-1,.031),2.07,199,1.44,0,1,False,False,False),
 'closeL': ((2.642,.082,.864),(-.11,1,.031),2.07,199,1.44,0,1,False,False,False),
 'set': ((-.97,0,1.965),(-.819,-.619,-.031),13.16,285,2.016,-13,289,False,False,False),
 'turn': ((-.97,0,1.965),(-.819,-.619,-.031),13.16,285,2.016,-13,313,False,False,False),
 'fold': ((-.97,0,1.965),(-.819,-.619,-.031),13.16,285,2.016,-13,337,False,False,False),
 'cross': ((-.80,0,1.27),(.32,-.57,-1),7.55,165,1.58,-3,273,False,False,False),
 'crossL': ((-.80,0,1.27),(.32,.57,-1),7.55,165,1.58,3,273,False,False,False),
 'port': ((.094,0,2.09),(-.015,1,.117),15.49,248,2.48,0,565,True,False,False),
 'land': ((.094,0,2.09),(-.05,-1,.053),15.49,326,2.48,0,601,True,False,True),
}
for job in wanted:
    start=time.time()
    t,eye,w,lens,aspect,roll,f,pair,cloth,apron=views[job]
    s.frame_set(f)
    extra.exclude=not pair
    study='Exterior study' in s
    if study:
        tail.set_open(cloth)
        fabric.set_visible(cloth)
    layer.update()
    ground.hide_render=not apron
    ground.location.z=-root.matrix_world.translation.z-.00006
    light(eye,False,False,eye[2]<-.43)
    if apron:rig.bounce.data.energy=1.64
    cam.matrix_basis=pose(t,eye,w*lens/36,roll)
    d.lens=lens
    r.resolution_x=int(rig.width)
    r.resolution_y=round(int(rig.width)/aspect)
    layer.update()
    p=out/(job+'.png')
    data=dict(shot=job,model=source.relative_to(E).as_posix(),source=digest,frame=f,paired=pair,
              pose=[list(a) for a in cam.matrix_basis],span=w,lens=lens,pixels=[r.resolution_x,r.resolution_y],samples=int(rig.ns),
              eye=eye,sun=[list(a) for a in rig.sun.matrix_basis],world=rig.w['Background'].inputs[1].default_value,
              key=rig.sun.data.energy,fill=rig.bounce.data.energy,apron=apron,cloth=cloth and study,
              open_cap=cloth and study,script=sha(Path(__file__)),studio=sha(C/'photos.py'),blender=rig.bpy.app.version_string)
    if p.exists() and p.with_suffix('.json').exists():
        old=json.loads(p.with_suffix('.json').read_text())
        if all(old.get(k)==v for k,v in json.loads(json.dumps(data)).items()) and sha(p)==old['image']:continue
        raise FileExistsError(p)
    r.filepath=str(p)
    rig.bpy.ops.render.render(write_still=True)
    data.update(seconds=round(time.time()-start,3),image=sha(p))
    p.with_suffix('.json').write_text(json.dumps(data,indent=1)+'\n')
    print('CAPTURED',job,rig.width,data['seconds'],flush=True)
assert digest==sha(source)
