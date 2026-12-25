"""V40 · local checks of the saved fuselage and grille blade meshes.

Body, rim, five blades and their five edge curves per side. The curved
fronts deliberately sit into the blade mesh. Units are model coordinates.
"""
import bpy,hashlib,sys,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'production/flight/visual/mk1-exterior'))
from interfaces import Pose,seated_islands

def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()


def crossings(a,centre=False,curve=False):
    hits=[]
    for i,j in a.tree.overlap(a.tree):
        if i>=j or not set(a.faces[i]).isdisjoint(a.faces[j]):continue
        if centre and not any(.85<p.x<1.24 and 2.24<p.z<2.46 and abs(p.y)>.6
                              for p in (a.points[x]for x in (*a.faces[i],*a.faces[j]))):continue
        # Evaluated Blender curves can duplicate the cap vertices. A cap
        # triangle sharing a complete geometric edge with the wall is seated.
        if curve and len({tuple(a.points[k])for k in a.faces[i]}.intersection(
                tuple(a.points[k])for k in a.faces[j]))>=2:continue
        hits.append([i,j])
    return hits


def examine(s,body,side,sign):
    def key(n):return 'SM_TJ_'+n+'_'+side
    rim,blade=map(key,('OvalRim','Oval'))
    caps=[key('OvalBar'+str(j))for j in range(-2,3)]
    parts=[rim,blade,*caps]
    skip=[key(n) for n in ('ShoulderRamp','ShoulderShade','ShoulderReturn','ShoulderTop',
                           'V1_Service','Wing','Cheek')]
    p=Pose(s,bpy.context.evaluated_depsgraph_get(),1,{body,*parts,*skip},[])
    seated_islands(p,parts,[body])
    a=p.surface(blade)
    b=p.surface(body)
    labels={v:i for i,row in enumerate(a.islands)for v in row}
    seats={labels[a.faces[i][0]]for i,_ in a.tree.overlap(b.tree)}
    tips=[]
    for x in caps:
        c=p.surface(x)
        attached=sorted({labels[a.faces[i][0]] for i,_ in a.tree.overlap(c.tree)})
        # Test both ends of the curve independently. The centre of the
        # edge should enter the wall even though part of the roll is visible.
        line=s.objects[x].data.splines[0].points
        depth=[]
        for tip in (line[0],line[-1]):
            t=tip.co
            z=b.tree.ray_cast((t.x,1.5*sign,t.z),(0.,-sign,0.),1.25)[0]
            depth.append(sign*(z.y-t.y))
        tips.append(dict(name=x,vanes=attached,seats=depth))
    overlaps={n:sum(len(p.surface(k).tree.overlap(p.surface(n).tree))
                    for k in parts)for n in skip}
    self={n:crossings(p.surface(n),n==body,n in caps)for n in [*parts,body]}
    # Probe the open slots at three heights. Cross each dark backing and
    # inspect the path out of the body for overlaps with either wing.
    samples=[]
    for i in range(6):
        for j in (-1,0,1):
            v=j*.42
            u=(i-2.5)*.313+.057*v
            pt=Vector((1.039-.108*u-.0024*v,1.5*sign,2.354+.046*v+.0048*u))
            d=Vector((0.,-sign,0.))
            x,normal,face,dist=b.tree.ray_cast(pt,d,1.25)
            assert x is not None
            hits=[n for n in [*parts,*skip]if p.surface(n).tree.ray_cast(pt,d,dist)[0] is not None]
            samples.append(dict(slot=i,height=j,hit=face,others=hits,
                                correct_side=bool(normal.y*sign>0.)))
    me=s.objects[blade].data
    me.calc_loop_triangles()
    uv=me.uv_layers['UV_Base'].data
    area=[]
    for t in me.loop_triangles:
        x,y,z=[uv[i].uv for i in t.loops]
        area.append(abs((y-x).cross(z-x))/2.)
    return dict(parts=p.rows[0],seats=sorted(seats),caps=tips,clearances=overlaps,
                self=self,samples=samples,smallest_blade_uv=min(area),review=p.review)



def retained(path):
    log=json.loads(path.with_suffix('.json').read_text())
    parent=path.with_name(log['parent'])
    assert sha(path)==log['sha256'] and sha(parent)==log['upstream']
    body=bpy.data.objects['SM_TJ_Body'].data
    with bpy.data.libraries.load(str(parent),link=False) as (src,dst):
        dst.meshes=[body.name]
    old=dst.meshes[0]
    assert body.has_custom_normals and old.has_custom_normals
    change={v.index for v in old.vertices if v.co!=body.vertices[v.index].co}
    by_vertices={tuple(f.vertices):f for f in body.polygons}
    removed=[]
    normals=uv=0.
    old_normal=[v.vector.copy() for v in old.corner_normals]
    new_normal=[v.vector.copy() for v in body.corner_normals]
    for t in old.polygons:
        new=by_vertices.pop(tuple(t.vertices),None)
        if new is None:
            removed.append(t.index)
            continue
        assert not change.intersection(t.vertices)
        assert new.material_index==t.material_index and new.use_smooth==t.use_smooth
        for i,j in zip(t.loop_indices,new.loop_indices,strict=True):
            normals=max(normals,(old_normal[i]-new_normal[j]).length)
            for layer in old.uv_layers:
                uv=max(uv,(layer.uv[i].vector-body.uv_layers[layer.name].uv[j].vector).length)
    assert all(len(t.vertices)==3 and .82<t.center.x<1.322 and 2.15<t.center.z<2.55
               for t in by_vertices.values())
    return dict(parent=log['upstream'],removed=removed,moved=sorted(change),
                retained=len(old.polygons)-len(removed),added=len(by_vertices),
                normal_error=normals,uv_error=uv,layers=len(old.uv_layers))

path=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert path.parent==w/'models' and bpy.app.background
s=bpy.context.scene
assert s.frame_current==1
out=dict(source=sha(path),script=sha(Path(__file__)),
         sides={side:examine(s,'SM_TJ_Body',side,sign)for side,sign in [('L',1),('R',-1)]},
         scope="Sampled at rest. No claim of watertightness or export readiness.")
out['body']=retained(path)
print('PATCH',out['body'])
for k,t in out['sides'].items():
    print(k,t['parts']['attached'],t['seats'],[x['vanes']for x in t['caps']],
          t['clearances'],[k for k,v in t['self'].items() if v],
          t['smallest_blade_uv'],t['review'],[d for d in t['samples']if d['others']or not d['correct_side']])
f=w/'tests'/(path.stem+'-grille.json')
if f.exists():assert json.loads(f.read_text())==out
else:f.write_text(json.dumps(out,indent=2)+'\n')
