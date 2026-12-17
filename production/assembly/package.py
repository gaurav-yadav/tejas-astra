"""Final local packaging. Remove stale append origins from the three local meshes.
Branch from the painted file, with the same geometry, normals, UVs, cameras and actions.
"""
import bpy,json,hashlib
from pathlib import Path
import numpy as np
src=Path(bpy.data.filepath)
base=Path.cwd()/'production'
assert bpy.app.background and src==base/'Tejas-P5-r01.blend'
ref=base/'evidence/P5-r01'
rev='P5-r02'
out=base/'evidence'/rev
dest=base/('Tejas-'+rev+'.blend')
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
info=json.loads((ref/'study.json').read_text())
sha=digest(src)
assert sha==info['sha256'] and not dest.exists() and not out.exists()
sc=bpy.context.scene
sc.frame_set(1)
def mesh_hash(m):
    h=hashlib.sha256()
    for records,field,k,typ in [(m.vertices,'co',3,'f'),(m.edges,'vertices',2,'i'),(m.loops,'vertex_index',1,'i'),(m.polygons,'material_index',1,'i'),(m.polygons,'loop_start',1,'i'),(m.corner_normals,'vector',3,'f')]+[(u.data,'uv',2,'f') for u in m.uv_layers]:
        a=np.empty(len(records)*k,dtype=typ)
        records.foreach_get(field,a);h.update(a.tobytes())
    for mat in m.materials:h.update(mat.name.encode())
    return h.hexdigest()
clean={}
for o in sc.objects:
    if o.type!='MESH' or not o.data.library_weak_reference:continue
    old=o.data
    assert old.users==1 and old.library is None
    assert Path(old.library_weak_reference.filepath).name=='Tejas-P4-prep-r02.blend'
    name=old.name
    h=mesh_hash(old)
    copy=old.copy()
    assert not copy.library_weak_reference and h==mesh_hash(copy)
    o.data=copy
    assert not old.users
    bpy.data.meshes.remove(old)
    copy.name=name
    clean[o.name]=h
assert set(clean)=={'SM_TJ_Body','SM_TJ_Cheek_L','SM_TJ_Cheek_R'}
assert not bpy.utils.blend_paths(absolute=True,packed=False,local=True)
assert not bpy.data.libraries
root=sc.objects['TJ • Root']
root['revision']=rev
root['source']=src.name
t=bpy.data.texts['START HERE • Tejas Mk1']
t.from_string(t.as_string().replace('P5-r01',rev))
sc.frame_set(1)
out.mkdir()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
info['finish_parent']=info['source']
info['finish_parent_sha256']=info['source_sha256']
info.update(revision=rev,source=src.name,source_sha256=sha,sha256=digest(dest),weak_origins_removed=clean)
(out/'study.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
(out/'materials.json').write_bytes((ref/'materials.json').read_bytes())
assert digest(src)==sha
print('Packaged',rev,info['sha256'][:16],len(clean))
