"""Check the saved, normally hidden rear cap option. Use actual parent transforms."""
import bpy,sys,hashlib,json
from pathlib import Path
from collections import Counter
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'production/flight/visual/mk1-exterior'))
from interfaces import Pose

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

w=Path.cwd()/'.research/mk1-exterior'
path=Path(bpy.data.filepath)
assert path.parent==w/'models' and bpy.app.background
s=bpy.context.scene
assert s.frame_current==1
p=Pose(s,bpy.context.evaluated_depsgraph_get(),1,{'SM_TJ_FinBase'},[])
both={}
for side in 'LR':
    label='SM_TJ_V1_ChuteOpen_'+side
    a=p.surface(label)
    assert s.objects[label].hide_render and s.objects[label].hide_viewport
    b=p.surface('SM_TJ_FinBase')
    idx={k:i for i,isle in enumerate(a.islands)for k in isle}
    hits=[]
    join=set()
    for i,j in a.tree.overlap(a.tree):
        if i>=j:continue
        g,h=a.faces[i],a.faces[j]
        q,t=idx[g[0]],idx[h[0]]
        if q==t:
            if not set(g)&set(h):hits.append((g,h))
        else:join.add(tuple(sorted((q,t))))
    chain={0}
    while True:
        old=len(chain)
        for u,v in join:
            if u in chain or v in chain:chain.update([u,v])
        if len(chain)==old:break
    loose=sorted(set(range(len(a.islands)))-chain)
    print('OPEN',side,len(a.islands),'SELF',len(hits),hits[:4],'LOOSE',loose)
    for island in loose[:10]:
        v=min(a.islands[island])
        print('AIR',side,island,v,tuple(round(q,6)for q in a.points[v]))
    cover=Counter(idx[a.faces[i][0]] for i,j in a.tree.overlap(b.tree))
    print('BASE',side,dict(cover))
    sign=1 if side=='L' else -1
    def ray(u,v):
        y=.101+.124*u
        z=2.541+.28*v
        return a.tree.ray_cast(Vector((-6.60,sign*y,z)),Vector((1.,0.,0.)),.30)[0] is None
    open_pixels=[ray(u,v) for u in (.51,.6,.69)for v in (.3,.332,.36)]
    above=[ray(u,.42)for u in (.51,.6,.69)]
    print('CUT',sum(open_pixels),sum(above))
    both[side]=dict(self_hits=len(hits),islands=len(a.islands),loose=loose,
                    seat=sum(cover.values()),window=sum(open_pixels),above=sum(above))
file=w/'tests'/(path.stem+'-cup.json')
out=dict(source=sha(path),script=sha(Path(__file__)),leaves=both,
         scope='Open cap as an option, no motion. Mesh contacts, linked islands and nine rear rays.')
if file.exists():assert json.loads(file.read_text())==out
else:file.write_text(json.dumps(out,indent=2)+'\n')
