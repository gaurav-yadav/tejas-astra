"""Read the saved spine and compare to its V28 parent in background Blender."""
from pathlib import Path
import bpy,json,hashlib
from mathutils.bvhtree import BVHTree

digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
here=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert bpy.app.background and here.parent==w/'models'
d=json.loads(here.with_suffix('.json').read_text())
parent=here.with_name(d['parent'])
assert digest(parent)==d['upstream'] and digest(here)==d['sha256']
m=bpy.data.objects['SM_TJ_Spine'].data
body=bpy.data.objects['SM_TJ_Body'].data
with bpy.data.libraries.load(str(parent),link=False)as (a,b):
    b.meshes=[m.name]
old=b.meshes[0]
assert old.has_custom_normals and m.has_custom_normals
for mesh in (m,old,body):mesh.calc_loop_triangles()
lookup={tuple(f.vertices):f for f in m.polygons}
error=0.;uv=0.;missing=[]
for f in old.polygons:
    if tuple(f.vertices) not in lookup:
        missing.append(f.index)
        continue
    same=lookup.pop(tuple(f.vertices))
    assert same.material_index==f.material_index
    for i,j in zip(f.loop_indices,same.loop_indices,strict=True):
        error=max(error,(old.corner_normals[i].vector-m.corner_normals[j].vector).length)
        for layer in old.uv_layers:
            uv=max(uv,(layer.data[i].uv-m.uv_layers[layer.name].data[j].uv).length)
def tree(mesh,faces):
    return BVHTree.FromPolygons([v.co for v in mesh.vertices],[list(t.vertices)for t in faces])
new=list(lookup.values())
assert all(len(f.vertices)==3 for f in new)
t=tree(m,new);hull=tree(body,body.polygons)
hit=t.overlap(hull)
gap=min(hull.find_nearest(m.vertices[i].co)[3]for f in new for i in f.vertices)
movement=max((p.co-m.vertices[p.index].co).length for p in old.vertices)
print('parent normal delta',error,'UV delta',uv,'movement',movement,'miss',missing)
print('triangles',len(new),'gap',gap,'hits',len(hit),'A',min(f.area for f in new))
assert set(missing)==set(d['changes']['spine_wedge']['old_faces'])
assert uv==movement==0. and not hit
assert error<.00035
result=dict(source=d['sha256'],parent=d['upstream'],checker=digest(Path(__file__)),
            kept=len(old.polygons)-len(missing),original_positions=len(old.vertices),
            removed=missing,added=len(new),normal_error=error,uv_error=uv,delta=movement,
            body_overlaps=len(hit),smallest_area=min(f.area for f in new),
            scope='Port wedge and original spine faces only, in the closed pose.')
target=w/'tests'/(here.stem+'-spine.json')
if target.exists():assert json.loads(target.read_text())==result
else:target.write_text(json.dumps(result,indent=2)+'\n')
assert digest(here)==d['sha256'] and digest(parent)==d['upstream']
