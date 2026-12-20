"""Compare evaluated hood surfaces to their pre-bevel and parent states.
Load two previous mesh datablocks into the disposable background process only.
No changes are saved to either file. Tests cover polygon surfaces at frame 1.
"""
import sys,bpy,hashlib,json,bmesh,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pass_art import NAMES,digest,eval_shape
src=Path(bpy.data.filepath)
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=read(src.with_name('study.json'))
s=bpy.context.scene
rt=s.objects['TJ • Root']
assert bpy.app.background and s.frame_current==1 and d['sha256']==sha(src)
assert d['revision']=='mac-visual-r24'
old=Path(d['direct_parent'])
assert sha(old)==d['direct_parent_sha256']and read(old.with_name('study.json'))['after']==d['before']
assert all(d['before'][k]==d['after'][k]for k in d['after']if k!='shapes')
previous={}
originals={n:s.objects[n] for n in NAMES}
with bpy.data.libraries.load(str(old),link=False)as (a,b):
    b.meshes=[originals[n].data.name for n in NAMES]
for n,m in zip(NAMES,b.meshes):
    ob=originals[n]
    edits=d['changes'][n]
    assert digest(m)==digest(ob.data)==edits['base']
    assert [p.vertices[:]for p in m.polygons]==[p.vertices[:]for p in ob.data.polygons]
    assert [p.material_index for p in m.polygons]==[p.material_index for p in ob.data.polygons]
    assert [p.uv[:]for v in m.uv_layers for p in v.data]==[p.uv[:]for v in ob.data.uv_layers for p in v.data]
    assert all(p.use_smooth for p in ob.data.polygons)
    assert sum(e.use_edge_sharp for e in ob.data.edges)==edits['sharp']
    prev=ob.copy()
    prev.data=m
    prev.modifiers[0].width,prev.modifiers[0].segments,prev.modifiers[0].angle_limit=edits['original_bevel']
    s.collection.objects.link(prev)
    previous[n]=prev
bpy.context.view_layer.update()
for n in NAMES:
    assert eval_shape(previous[n])==d['changes'][n]['before']
    assert eval_shape(originals[n])==d['changes'][n]['after']
dg=bpy.context.evaluated_depsgraph_get()
def shape(o,details=False):
    ob=o.evaluated_get(dg)
    xf=rt.matrix_world.inverted()@ob.matrix_world
    m=ob.to_mesh()
    pts=[xf@v.co for v in m.vertices]
    m.calc_loop_triangles()
    t=[p.vertices[:]for p in m.loop_triangles]
    tree=BVHTree.FromPolygons(pts,t,all_triangles=True)
    stats={}
    if details:
        bm=bmesh.new();bm.from_mesh(m);bm.normal_update()
        assert min(f.calc_area()for f in bm.faces)>1e-12
        stats=dict(points=len(pts),triangles=len(t),nonmanifold=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges),
             span=[[min(a[j]for a in pts),max(a[j]for a in pts)]for j in range(3)])
        bm.free()
        stats['disjoint_hits']=sum(i<j and not set(t[i]).intersection(t[j])for i,j in tree.overlap(tree))
        assert all(.9<v.vector.length<1.1 for v in m.corner_normals)
    ob.to_mesh_clear()
    return pts,tree,stats
def near(o):
    if o in previous.values() or o in originals.values() or o.type not in ('MESH','CURVE'):return False
    if o.hide_render or not o.name.startswith('SM_TJ_'):return False
    xf=rt.matrix_world.inverted()@o.matrix_world
    q=[xf@Vector(v)for v in o.bound_box]
    return all(min(p[i]for p in q)<high and max(p[i]for p in q)>low for i,(low,high)in enumerate([(3.31,3.67),(-.31,.31),(2.25,2.59)]))
fixed={o.name:shape(o)[1] for o in s.objects if near(o)}
report=dict(sha256=d['sha256'],parent=sha(old),script=sha(Path(__file__)),tested=len(fixed),surfaces={},
  limits='Vertex distances to the opposite evaluated surface. Existing joins and nested pieces can intersect. No continuous clearance or real world dimension is implied.')
stages=[{n:shape(q[n],True)for n in NAMES}for q in [previous,originals]]
for n in NAMES:
    data=[]
    pair=[]
    for stage,other in zip(stages,stages[::-1]):
        pts,tree,stats=stage[n]
        checks=dict(fixed)
        checks.update({k:item[1]for k,item in stage.items()if k!=n})
        stats['crossings']={k:len(tree.overlap(v))for k,v in checks.items()if tree.overlap(v)}
        stats['vertex_distance_to_other']=max(other[n][1].find_nearest(p)[3]for p in pts)
        data.append(stats)
    before,after=data
    current=dict(before=before,after=after,
        new_contacts=sorted(set(after['crossings'])-set(before['crossings'])),
        lost_contacts=sorted(set(before['crossings'])-set(after['crossings'])))
    report['surfaces'][n]=current
    print('Checked',n,before['nonmanifold'],after['nonmanifold'],(before['disjoint_hits'],after['disjoint_hits']),
        [round(t['vertex_distance_to_other'],6)for t in data],current['new_contacts'],current['lost_contacts'])
    assert after['nonmanifold']==before['nonmanifold']==0
    assert after['disjoint_hits']<=before['disjoint_hits'] and not current['new_contacts']
    assert max(t['vertex_distance_to_other']for t in data)<.009
assert d['sha256']==sha(src)
with src.with_name('hood-check.json').open('x')as out:json.dump(report,out,indent=1);out.write('\n')
