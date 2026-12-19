"""Measure the two new terminations and verify the retained moving group.
The two little joins to the artwork are intentional. The canopy sweep is a
separate fixed-surface test. No physical fit or construction is implied."""
import bpy,bmesh,hashlib,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(bpy.data.filepath)
s=bpy.context.scene
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import pass_art as art
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
info=json.loads(p.with_name('study.json').read_text())
parent=json.loads(Path(info['direct_parent']).with_name('study.json').read_text())
assert s.frame_current==1 and bpy.app.background and s['Mac study']==info['revision']=='mac-visual-r33'
assert sha(p)==info['sha256'] and info['direct_parent_sha256']==sha(info['direct_parent'])==art.PARENT
assert parent['after']==info['before']
for k in ['timeline','objects','actions','lighting','slots','packed','curves','eyes']:
    assert info['after'][k]==info['before'][k]
for path,digest in info['scripts'].items():assert sha(path)==digest
def tree(v,tri):
    return BVHTree.FromPolygons(v,tri,all_triangles=True)
def geo(ob,ev):
    o=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()) if ev else ob
    m=o.to_mesh() if ev else o.data
    pos=s.objects['TJ • Root'].matrix_world.inverted()@ob.matrix_world
    v=[pos@a.co for a in m.vertices]
    m.calc_loop_triangles()
    tri=[list(t.vertices)for t in m.loop_triangles]
    assert min(t.area for t in m.loop_triangles)>1.e-12
    if ev:o.to_mesh_clear()
    return v,tri
def unsupported(v,t):
    b=tree(v,t)
    return sum(a<k and set(t[a]).isdisjoint(t[k])for a,k in b.overlap(b))
ctrl=s.objects['CTRL_TJ_Canopy']
rim=s.objects[art.RIM]
trim=s.objects[art.TRIM]
assert rim.parent==trim.parent==ctrl and len(ctrl.children)==22
assert len(trim.data.vertices)==558+250
vertices,tri=geo(trim,False)
assert len(vertices)==808
old=[row for row in tri if max(row)<558]
band=[row for row in tri if min(row)>=558]
assert len(old)+len(band)==len(tri)
loop=tree(vertices,band)
contacts={}
for ev,name in [(False,'base'),(True,'evaluated')]:
    vs,fs=geo(rim,ev)
    edge=tree(vs,fs)
    joins=loop.overlap(edge)
    segments={min(row)//10 for i,_ in joins for row in [[v-558 for v in band[i]]]}
    intersections=unsupported(vs,fs)
    print(name,len(joins),sorted(segments),'rim crossings',intersections)
    assert any(x<5 for x in segments)and any(x>18 for x in segments)
    assert all(x<6 or x>17 for x in segments)
    assert not intersections
    contacts[name]=dict(intersections=len(joins),tube_segments=sorted(segments),rim_self_crossings=intersections)
assert not unsupported(vertices,band)
extras=len(loop.overlap(tree(vertices,old)))
print('Existing fitting joins',extras)
result=dict(source=sha(p),parent=art.PARENT,check=sha(__file__),tube_self_crossings=0,
            endpoints=contacts,existing_fitting_joins=extras,scope='Only the added loop against the raised rim and adjacent fittings. Intersections at both ends hold the loop to this rigid moving assembly. The canopy sweep records fixed surface tests.')
dest=p.with_name('loop-check.json')
dest.write_text(json.dumps(result,indent=1)+'\n')
