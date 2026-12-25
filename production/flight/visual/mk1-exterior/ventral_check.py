"""V38 · check the saved fixed sheets, the contact of all separate islands,
the outer faces against the body, and the web map shared with moving tips.
"""
import bpy,hashlib,sys,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'production/flight/visual/mk1-exterior'))
from interfaces import Pose,seated_islands

def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()

path=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert path.parent==w/'models' and bpy.app.background
s=bpy.context.scene
assert s.frame_current==1
base='SM_TJ_Body'
edge='SM_TJ_V2_Belly_Rear'
parts=['SM_TJ_'+obj for obj in ('Cheek_L','Cheek_R','V1_CentreSkin')]
p=Pose(s,bpy.context.evaluated_depsgraph_get(),1,{base,edge,*parts},[])
seated_islands(p,[edge],[base])
a=p.surface(edge)
b=p.surface(base)
labels={i:j for j,rest in enumerate(a.islands)for i in rest}
touch=sorted(set(labels[a.faces[i][0]] for i,j in a.tree.overlap(b.tree)))
hits=sum(1 for i,j in a.tree.overlap(a.tree) if i<j and
         labels[a.faces[i][0]]==labels[a.faces[j][0]] and
         not set(a.faces[i]).intersection(a.faces[j]))
clearances={n:len(a.tree.overlap(p.surface(n).tree))for n in parts}
# Interior samples across the two large panels and two outer gold marks.
offsets={k:[]for k in touch}
for tri in a.faces:
    k=labels[tri[0]]
    if k not in offsets:continue
    u,v,r=(a.points[i]for i in tri)
    if (v-u).cross(r-u).normalized().z>-.25:continue
    for pt in ((u+v+r)/3,(u+v)/2,(v+r)/2,(r+u)/2):
        q=b.tree.ray_cast((pt.x,pt.y,.85),(0.,0.,1.),1.)[0]
        offsets[k].append(q.z-pt.z)
outer=[dict(island=k,count=len(d),below=sum(z<.0001 for z in d),lo=min(d),hi=max(d))
       for k,d in offsets.items()]
out=dict(source=sha(path),script=sha(Path(__file__)),details=p.rows[0],separate=clearances,
         self_hits=hits,outer=outer,review=p.review,
         scope="Partial seat and triangle checks at frame 1, not general collision proof.")
print('VENTRAL',out)
f=w/'tests'/(path.stem+'-ventral.json')
if f.exists():assert json.loads(f.read_text())==out
else:f.write_text(json.dumps(out,indent=2)+'\n')
