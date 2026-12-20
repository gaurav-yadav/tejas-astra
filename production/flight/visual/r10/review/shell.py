"""Compare the actual parent and candidate body faces in disposable Blender.
Read the parent mesh locally in memory. No source file is written.
"""
from pathlib import Path
from math import degrees
import sys,json,hashlib,bpy,bmesh
from mathutils import Vector as V
assert bpy.app.background
src=Path(bpy.data.filepath)
folder=src.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
doc=json.loads((folder/'study.json').read_text())
checks=json.loads((folder/'plate-check.json').read_text())
before=Path(doc['direct_parent'])
assert doc['sha256']==checks['sha256']==sha(src) and sha(before)==doc['direct_parent_sha256']
def boundary(m):
    b=bmesh.new();b.from_mesh(m)
    edges=sorted(sorted([tuple(round(c,6)for c in v.co)for v in e.verts])for e in b.edges if not e.is_manifold)
    b.free()
    return hashlib.sha256(json.dumps(edges).encode()).hexdigest()
def records(m):
    points=[tuple(v.co)for v in m.vertices]
    faces={}
    for f in m.polygons:
        key=tuple(sorted(points[j] for j in f.vertices))
        assert key not in faces
        corners={}
        for i in f.loop_indices:
            pt=points[m.loops[i].vertex_index]
            corners[pt]=(m.corner_normals[i].vector.copy(),[q.data[i].uv.copy()for q in m.uv_layers])
        faces[key]=(f.material_index,tuple(f.normal),corners)
    return faces
current=bpy.context.scene.objects['SM_TJ_Body'].data
with bpy.data.libraries.load(str(before.resolve()),link=False) as (a,b):
    assert current.name in a.meshes
    b.meshes=[current.name]
prior=b.meshes[0]
assert boundary(prior)==checks['skin']['boundary_signature']==boundary(current)
assert list(current.uv_layers.keys())==list(prior.uv_layers.keys())
old,new=records(prior),records(current)
outside=old.keys()&new.keys()
retired=old.keys()-new.keys()
added=new.keys()-old.keys()
assert len(retired)==30 and all(min(p[0]for p in f)>-5.033 and max(p[0]for p in f)<-4.109 for f in retired)
assert sum(sum(p[1] for p in k)>0 for k in retired)==15
norm=[];uv=[];dots=[]
for k in outside:
    m,n,c=old[k];q,r,h=new[k]
    assert m==q and c.keys()==h.keys()
    dots.append(V(n).dot(V(r)))
    for vert in c:
        a,b=c[vert];d,e=h[vert]
        norm.append(degrees(a.angle(d,0.)))
        uv.extend((u-v).length for u,v in zip(b,e))
out=dict(sha256=sha(src),parent=sha(before),script=sha(Path(__file__)),common_faces=len(outside),replaced_faces=len(retired),
   replacement_faces=len(added),shared_corners=len(norm),max_corner_normal_degrees=max(norm),min_face_normal_dot=min(dots),
   max_uv_delta=max(uv),boundary=boundary(prior),note='Unchanged body faces found by exact vertex coordinates. UV checks include all three original maps. The boundary comparison is unordered to six decimals. Matching a prior mesh says nothing about real dimensions or visual fidelity.')
print(out)
assert max(uv)<.000001 and min(dots)>.99999 and max(norm)<.25
with (folder/'shell-check.json').open('x')as f:json.dump(out,f,indent=1);f.write('\n')
