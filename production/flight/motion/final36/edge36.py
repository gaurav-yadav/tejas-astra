"""Identify surfaces at the upper seam of the filmed nose doors.
Run in a clean background copy of 36 after the original detail renders.
The film and its lighting are immutable. A ray identifies a geometric
surface, not the full contribution to an antialiased pixel.
"""
from pathlib import Path
import bpy,math,json,hashlib,sys,itertools
from mathutils import Matrix,Vector as V
from collections import Counter
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home))
from cameras import REVISION,shot,filekey
src=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert bpy.app.background and sha(src)==REVISION
s=bpy.context.scene
root=s.objects['TJ • Root']
work=Path('.research/mac-visual-r36')
scratch=work/'cut/turn'
scratch.mkdir(exist_ok=True,parents=True)
samples=(304,310,315,319,324,329,334,337)
def row(x):
    return round(235.6-(x-512)*.1545)
def examine(f):
    loc=work/'shots/take1'/filekey('detail',f)
    d=json.loads(loc.with_suffix('.json').read_text())
    assert sha(loc.with_suffix('.png'))==d['image']
    assert d['source']==REVISION and d['projection']=='ORTHO' and d['frame']==f and not d['tanks']
    assert d['wrapper']==sha(home/'shoot.py') and d['script']==sha(home/'cameras.py')
    assert d['lens']=='nose'and d['anchor']=='air'
    s.frame_set(f)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    mat=Matrix(d['world_camera'])
    rel=root.matrix_world.inverted()@mat
    assert max(abs(a-b)for r,t in zip(rel,d['transform'])for a,b in zip(r,t))<1.e-5
    forward=-(mat.to_3x3().col[2]).normalized()
    w,h=d['size'];k=d['span']/w
    assert (w,h)==(1280,720)
    # Start 1.9 units in front of the small region of interest to omit
    # the hidden ground. No geometry was staged in the recorded air view.
    lower,upper=390,865
    table={};counts=Counter();lines=[]
    for x in range(lower,upper):
        y0=row(x)-23
        hit=[]
        for y in range(y0,y0+46):
            origin=mat@V(((x+.5-w/2)*k,(h/2-y-.5)*k,-33.1))
            ok,p,n,i,o,_=s.ray_cast(dg,origin,forward,distance=3.8)
            name=o.name if ok else 'Beyond local window'
            if ok:assert not o.hide_render,name
            hit.append(table.setdefault(name,len(table)))
            counts[name]+=1
        lines.append([y0,[[idx,len(list(group))]for idx,group in itertools.groupby(hit)]])
    print(f,dict(counts),flush=True)
    return dict(frame=f,source=REVISION,image=d['image'],camera=mat.to_translation()[:],
        world=d['world_camera'],span=d['span'],size=d['size'],x=lower,names=list(table),columns=lines,
        totals=dict(counts),script=sha(Path(__file__)))
for f in samples:
    file=scratch/f'edge-{f:04d}.json'
    if file.exists():
        saved=json.loads(file.read_text())
        assert saved['script']==sha(Path(__file__))and saved['source']==REVISION
        continue
    value=examine(f)
    with file.open('x')as h:json.dump(value,h,separators=(',',':'))
assert sha(src)==REVISION
