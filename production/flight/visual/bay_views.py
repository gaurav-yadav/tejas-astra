"""Sample the real roof strip on the reviewed jet and test sightlines to it.
This diagnostic does not establish unknown interior detail or certify travel.
"""
from pathlib import Path
from mathutils import Matrix,Vector
from collections import Counter
import bpy,json,hashlib
src=Path(bpy.data.filepath)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=sha(src)
assert bpy.app.background and digest==json.loads((src.parent/'study.json').read_text())['sha256']
s=bpy.context.scene
jet=s.objects['TJ • Root']
def prep(frame):
    s.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    T=jet.matrix_world.copy()
    return dg,T
def hit(dg,p,d,lim=45):
    direction=d.normalized()
    for i in range(12):
        ok,position,normal,f,obj,M=s.ray_cast(dg,p,direction,distance=lim)
        if not ok:break
        if obj.name.startswith(('SM_TJ_','SK_TJ_')) and not obj.hide_render:return obj.name,position
        p=position+direction*.001
    return '',None

def probe(side):
    directory=Path.cwd()/'production/evidence/mac-visual-r03/v03'
    lens=json.loads((directory/'day-footL.json').read_text())['photos']['upper'+side+'-day.png']['recipe']
    dg,T=prep(lens['frame'])
    mat=Matrix(lens['transform'])
    w,h=lens['resolution']
    counts=Counter()
    surfaces=[]
    for yi in range(23):
        for xi in range(33):
            axis=mat.to_3x3()@Vector((((xi+.5)/33-.5)*36/lens['lens_mm'],(.5-(yi+.5)/23)*36*h/w/lens['lens_mm'],-1))
            obj,point=hit(dg,mat.translation,axis)
            counts[obj]+=1
            if obj=='SM_TJ_Wing_'+side:surfaces.append(T.inverted()@point)
    assert surfaces
    sign=1 if side=='L' else -1
    views={'walk':(.628,sign,.25),'number':(1,.333*sign,-.028),'well':(.769,.517*sign,-.703),
           'below':(0,0,-1),'rear':(-.77,.52*sign,-.703),'opposite':(.386,-.713*sign,-.391)}
    results={}
    for frame in [1,241,260,269,274,281,289,299,306,337]:
        dg,T=prep(frame)
        seen={}
        for name,view in views.items():
            axis=T.to_3x3()@Vector(view).normalized()
            n=0
            for p in surfaces:
                looking_at=T@p
                obj,point=hit(dg,looking_at+axis*14,-axis,14.03)
                if point is not None and (point-looking_at).length<.0015:n+=1
            seen[name]=n
        results[str(frame)]=seen
    print(side,dict(counts),results,flush=True)
    return dict(roof_lens=counts,strip_samples=len(surfaces),
                coordinate_range=[[round(min(t),4),round(max(t),4)] for t in zip(*surfaces)],
                camera_direction=views,visible_samples=results)
out=dict(sha256=digest,script=sha(__file__),method='Grid of 33 by 23 across the Visual 03 upper lens at frame 274. For each first wing hit, recast from six external parallel directions at different frames. Count only the same world point within 0.0015 in the model after root motion. This is a visibility diagnostic, independent of lighting. Directions use model axes. Counts are sampled rays, not pixels, measurements or a quality score.',sides={k:probe(k) for k in ['L','R']})
assert sha(src)==digest
with (src.parent/'bay-rays.json').open('x') as f:json.dump(out,f,indent=1)
