"""Reopen and inspect visible overlapping surfaces around the aft metal."""
import bpy,hashlib,json,sys
from pathlib import Path
from itertools import combinations
from collections import Counter
sys.path.insert(0,str(Path.cwd()/'production/flight/visual/mk1-exterior'))
from interfaces import Surface
from petals import SHEET

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

w=Path.cwd()/'.research/mk1-exterior'
path=Path(bpy.data.filepath)
assert path.parent==w/'models' and bpy.app.background
label=path.stem
s=bpy.context.scene
assert s.frame_current==1 and not bpy.data.is_dirty
deps=bpy.context.evaluated_depsgraph_get()
items=['Sheet','RimEdgeReturns','RimFoldedLining','Rim','RearRecess','RimInnerRoll',
       'CollarEdge','Collar','Back','FinBase']
parts={}
self_hits={}
manifold={}
numbers={}
for k in items:
    obj=s.objects[SHEET if k=='Sheet' else 'SM_TJ_'+k].evaluated_get(deps)
    shape=parts[k]=Surface(obj,obj.matrix_basis)
    if k not in items[:3]:continue
    numbers[k]=len(shape.islands)
    same=[(i,j)for i,j in shape.tree.overlap(shape.tree)
          if i<j and not set(shape.faces[i]).intersection(shape.faces[j])]
    self_hits[k]=len(same)
    directed=Counter((f[i-1],f[i])for f in shape.faces for i in range(3))
    manifold[k]=sum(n!=1 or directed[b,a]!=1 for (a,b),n in directed.items())
    print('SURFACE',k,numbers[k],manifold[k],self_hits[k],same[:3])

hits={}
for a,b in combinations(items,2):
    if a not in numbers and b not in numbers:continue
    contact=parts[a].tree.overlap(parts[b].tree)
    if not contact:continue
    face=parts[a].faces[contact[0][0]]
    example=tuple(round(x,6)for x in parts[a].points[face[0]])
    print('CONTACT',a,b,len(contact),example)
    hits[a+'/'+b]=len(contact)
out=w/'tests'/(label+'-metal.json')
result=dict(source=sha(path),test=sha(Path(__file__)),islands=numbers,self_hits=self_hits,
            boundary_or_winding=manifold,hits=hits,
            scope='Evaluated surfaces at rest. Triangle pairs including designed seats. No clearance inference.')
if out.exists():assert json.loads(out.read_text())==result
else:out.write_text(json.dumps(result,indent=2)+'\n')
