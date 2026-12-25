"""V43 · inspect the evaluated shoulders on the saved model.

Check for contact with all three neighbouring skins, clearance to the
grille and fitted details, and a buried perimeter. The signed height is
a vertical sample in scene units, not a physical section measurement.
"""
import bpy,hashlib,sys,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'production/flight/visual/mk1-exterior'))
from interfaces import Pose


def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()


def check(side,s,nc,nr):
    key=lambda part:'SM_TJ_'+part+'_'+side
    band=key('ShoulderRamp')
    skin=['SM_TJ_Body',key('Wing'),key('Cheek')]
    clear=[key(n)for n in ('V1_Service','Oval','OvalRim','ShoulderShade','ShoulderReturn',
                            'ShoulderTop','Sill','V42_Fleck')]
    clear+=['SM_TJ_V42_PortCircle'if side=='L'else 'SM_TJ_V1_Shoulder_R']
    p=Pose(s,bpy.context.evaluated_depsgraph_get(),1,{band,*skin,*clear},[])
    a=p.surface(band)
    assert len(a.islands)==1
    crossings=[(i,j)for i,j in a.tree.overlap(a.tree)
               if i<j and set(a.faces[i]).isdisjoint(a.faces[j])]
    active={n:len(a.tree.overlap(p.surface(n).tree))for n in skin}
    avoid=[n for n in clear if a.tree.overlap(p.surface(n).tree)]
    count=nc*nr
    assert len(a.points)==2*count
    host=[p.surface(n).tree for n in skin]
    def height(v):
        hits=[tree.ray_cast((v.x,v.y,3.5),(0,0,-1),2.)[0]for tree in host]
        return v.z-max(q.z for q in hits if q)
    boundary={}
    for k,r in [('front',[(nr-1)*nc+j for j in range(nc)]),('rear',list(range(nc))),
                ('inboard',list(range(0,count,nc))),('outboard',list(range(nc-1,count,nc)))]:
        h=[]
        for shift in (0,count):
            for j,i in zip(r,r[1:]):
                x,y=a.points[j+shift],a.points[i+shift]
                h.extend(height(x.lerp(y,f*.25)) for f in range(5))
        boundary[k]=dict(heights=[min(h),max(h)],samples=len(h))
    top=[height(a.points[i])for i in range(6,count,nc)if .57<a.points[i].x<1.547]
    mesh=s.objects[band].data
    mesh.calc_loop_triangles()
    uv=mesh.uv_layers.active.data
    area=[]
    for t in mesh.loop_triangles:
        x,y,z=[uv[i].uv for i in t.loops]
        area.append((y-x).cross(z-x)*.5)
    return dict(overlaps=active,other=avoid,crossings=crossings[:12],crown=[min(top),max(top)],
                edge=boundary,uv=[min(area),max(area)])


path=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert path.parent==w/'models' and bpy.app.background
scene=bpy.context.scene
assert scene.frame_current==1
edits=json.loads(path.with_suffix('.json').read_text())['changes']
log=edits['shoulder_ledge' if 'shoulder_ledge' in edits else 'root_shade']
rec=dict(source=sha(path),check=sha(Path(__file__)),sides={})
for side in 'LR':
    nc,nr=[log[side][k]for k in ('columns','rows')]
    q=rec['sides'][side]=check(side,scene,nc,nr)
    print(side,q)
for q in rec['sides'].values():
    assert all(q['overlaps'].values()) and not q['other'] and not q['crossings']
    assert min(q['crown'])>.0001 and min(q['uv'])>0
    assert all(v['heights'][1]<-.00001 for v in q['edge'].values())
(w/'tests'/f'{path.stem}-ledge.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n')
