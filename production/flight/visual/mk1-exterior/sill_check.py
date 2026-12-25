"""V36 · inspect the saved sill and both static rear options in their authored space."""
import bpy,hashlib,sys,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'production/flight/visual/mk1-exterior'))
from interfaces import Pose,seated_islands

def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()

def internal(a):
    labels={i:j for j,rest in enumerate(a.islands)for i in rest}
    return sum(1 for i,j in a.tree.overlap(a.tree) if i<j and
               labels[a.faces[i][0]]==labels[a.faces[j][0]] and
               not set(a.faces[i]).intersection(a.faces[j]))

path=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert path.parent==w/'models' and bpy.app.background
s=bpy.context.scene
assert s.frame_current==1
base='SM_TJ_FinBase'
edge='SM_TJ_V36_LowerFrame'
caps=['SM_TJ_V1_Chute'+state+'_'+side for state in ('Open','Closed')for side in 'LR']
parts=[*caps,'SM_TJ_CrownCapSeam','SM_TJ_Rim']
p=Pose(s,bpy.context.evaluated_depsgraph_get(),1,{base,edge,*parts},[])
seated_islands(p,[edge],[base])
a=p.surface(edge)
b=p.surface(base)
clearances={n:len(a.tree.overlap(p.surface(n).tree))for n in parts}
out=dict(source=sha(path),script=sha(Path(__file__)),details=p.rows[0],separate=clearances,
         self_hits={base:internal(b),edge:internal(a)},review=p.review,
         scope="Sill contacts and static surfaces only. Both combinations checked separately.")
print('CENTRE',out)
f=w/'tests'/(path.stem+'-sill.json')
if f.exists():assert json.loads(f.read_text())==out
else:f.write_text(json.dumps(out,indent=2)+'\n')
