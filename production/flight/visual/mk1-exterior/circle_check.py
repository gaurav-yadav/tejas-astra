"""V42 · reopened seating of three small pieces on the curved fuselage."""
import bpy,hashlib,json,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'production/flight/visual/mk1-exterior'))
from interfaces import Pose,seated_islands


def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()


path=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert path.parent==w/'models' and bpy.app.background
scene=bpy.context.scene
assert scene.frame_current==1
body='SM_TJ_Body'
rec=dict(source=sha(path),check=sha(Path(__file__)),marks={})
for side,sign in [('L',1),('R',-1)]:
    key=lambda n:'SM_TJ_'+n+'_'+side
    marks=[(key('V42_Fleck'),14,5)]
    if side=='L':marks.append(('SM_TJ_V42_PortCircle',40,15))
    avoid=[key(n)for n in ('Wing','ShoulderRamp','ShoulderShade','ShoulderTop','ShoulderReturn',
                           'Sill','V1_Service','Oval','OvalRim','Cheek')]
    if side=='R':avoid.append('SM_TJ_V1_Shoulder_R')
    parts=[n for n,_,_ in marks]
    pose=Pose(scene,bpy.context.evaluated_depsgraph_get(),1,{body,*parts,*avoid},[])
    b=pose.surface(body)
    seated_islands(pose,parts,[body])
    for n,steps,rows in marks:
        a=pose.surface(n)
        assert len(a.islands)==1 and len(a.points)==(rows+1)*steps+2
        def measure(p):
            q=b.tree.ray_cast((p.x,sign*1.7,p.z),(0.,-sign,0.),1.4)[0]
            assert q and q.y*sign>.399
            return sign*(p.y-q.y)
        outer=[]
        rear=[]
        for i,point in enumerate(a.points):
            visible=steps<=i<steps*rows or i==len(a.points)-1
            (outer if visible else rear).append(measure(point))
        display=set(range(steps,rows*steps))|{len(a.points)-1}
        for face in a.faces:
            count=len(display.intersection(face))
            if 0<count<len(face):continue
            points=[a.points[i]for i in face]
            centre=sum(points,Vector())/len(points)
            for v,u in zip(points,points[1:]+points[:1]):
                for sample in (centre,(v+u)/2,(v+centre)/2):
                    (outer if count else rear).append(measure(sample))
        hits=[x for x in avoid+parts if x!=n and pose.surface(x).tree.overlap(a.tree)]
        selfs=[(i,j)for i,j in a.tree.overlap(a.tree)
               if i<j and set(a.faces[i]).isdisjoint(a.faces[j])]
        stats=rec['marks'][n]=dict(face=[min(outer),max(outer)],hidden=[min(rear),max(rear)],
                                  samples=[len(outer),len(rear)],hits=hits,crossings=selfs[:9])
        print(n,stats)
for mark in rec['marks'].values():
    assert mark['face'][0]>.00007 and mark['hidden'][1]<-.00007
    assert not mark['hits'] and not mark['crossings']
(w/'tests'/f'{path.stem}-circle.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n')
