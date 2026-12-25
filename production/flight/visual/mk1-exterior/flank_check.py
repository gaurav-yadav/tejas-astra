"""Compare the two lower quarter patches with the saved V31 skin."""
from pathlib import Path
import bpy,hashlib,json
from mathutils.bvhtree import BVHTree

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

p=Path(bpy.data.filepath)
w=Path.cwd()/'.research/mk1-exterior'
assert bpy.app.background and p.parent==w/'models'
log=json.loads(p.with_suffix('.json').read_text())
parent=p.with_name(log['parent'])
assert sha(p)==log['sha256'] and sha(parent)==log['upstream']
obj=bpy.data.objects['SM_TJ_Body']
mesh=obj.data
with bpy.data.libraries.load(str(parent),link=False) as (source,target):
    target.meshes=[mesh.name]
old=target.meshes[0]
assert mesh.has_custom_normals and old.has_custom_normals
movement=max((v.co-mesh.vertices[v.index].co).length for v in old.vertices)
current={tuple(f.vertices):f for f in mesh.polygons}
missing=[]
normal=uv=0.
for f in old.polygons:
    twin=current.pop(tuple(f.vertices),None)
    if twin is None:
        missing.append(f.index)
        continue
    assert twin.material_index==f.material_index and twin.use_smooth==f.use_smooth
    for i,j in zip(f.loop_indices,twin.loop_indices,strict=True):
        normal=max(normal,(old.corner_normals[i].vector-mesh.corner_normals[j].vector).length)
        for layer in old.uv_layers:
            uv=max(uv,(layer.uv[i].vector-mesh.uv_layers[layer.name].uv[j].vector).length)
print('Replaced',missing,'movement',movement,'retained normal and UV errors',normal,uv)
assert missing==[1332,1345] and uv==movement==0. and normal<.0004
pts=[v.co for v in mesh.vertices]
parts={}
for side,sign in [('L',1),('R',-1)]:
    patch=[f for f in current.values()if f.center.y*sign>0]
    assert len(patch)==len(current)//2
    assert all(len(f.vertices)==3 and -4.111<f.center.x<-3.739 for f in patch)
    assert {f.material_index for f in patch}=={0,5,6}
    local=BVHTree.FromPolygons(pts,[list(f.vertices)for f in patch],all_triangles=True)
    for a,b in local.overlap(local):
        assert set(patch[a].vertices).intersection(patch[b].vertices)
    for stem in ('Wing_','V1_FloorGrille_'):
        other=bpy.data.objects['SM_TJ_'+stem+side]
        assert other.matrix_basis.is_identity and other.parent==obj.parent
        assert not local.overlap(BVHTree.FromObject(other,bpy.context.evaluated_depsgraph_get()))
    parts[side]=len(patch)
result=dict(saved=sha(p),parent=sha(parent),script=sha(Path(__file__)),added=parts,removed=missing,
            kept=len(old.polygons)-2,prior_vertices=len(old.vertices),movement=movement,
            normal_error=normal,uv_error=uv,
            scope='Retained raw body faces and local patch against itself, wing and grille at rest.')
out=w/'tests'/(p.stem+'-flank.json')
if out.exists():assert json.loads(out.read_text())==result
else:out.write_text(json.dumps(result,indent=2)+'\n')
print('Flank patch triangles',parts)
