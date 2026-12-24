"""Reproducible, additive visual branch. Only run on the isolated byte copy of H01.
blender -b .../h01-v1/source/Tejas-Mk1.blend -P build.py -- label section ...
label 'candidate' reserves the top-level reviewed file. No prior output is replaced.
"""
import bpy,sys,hashlib,json,re,importlib,time
from pathlib import Path
C=Path(__file__).resolve().parent
E=C.parents[2]/'evidence'/'h01-v1'
project=E.parents[2]
sys.path.insert(0,str(C))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=Path(bpy.data.filepath).resolve()
assert bpy.app.background and src==E/'source'/'Tejas-Mk1.blend'
digest=json.loads((E.parent/'hardware-h01/reopen.json').read_text())['sha256']
assert sha(src)==digest==sha(project/'Tejas-Mk1.blend')
s=bpy.context.scene
pair=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert pair.exclude and (s.frame_start,s.frame_current,s.frame_end)==(1,1,673)
assert len(bpy.data.actions)==32 and len(s.objects)==672 and s.get('Hardware study','').startswith('H01')
tag,*sections=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch(r'[a-z]+[a-z0-9-]*',tag) and sections
assert set(sections)<=set('covers links belly chin lamps forward sill brakes tail wing tanks trim fork brace shoulder marks printing fabric'.split())
dest=E if tag=='candidate' else E/'iterations'/tag
dest.mkdir(exist_ok=True,parents=True)
model=dest/'Tejas-Mk1-H01-V1.blend'
record=dest/'study.json'
assert not model.exists() and not record.exists()
doc=dict(revision='H01-V1',study=tag,parent='Tejas-Mk1.blend',direct_parent_sha256=digest,blender=bpy.app.version_string,
         file=model.name,scripts={'build.py':sha(Path(__file__))},sections=sections,notes={})
for name in sections:
    print('Applying',name,flush=True)
    mod=importlib.import_module(name)
    assert Path(mod.__file__).parent==C
    doc['scripts'][name+'.py']=sha(C/(name+'.py'))
    if name=='belly':doc['scripts']['underside.py']=sha(C/'underside.py')
    doc['notes'][name]=mod.apply()
    bpy.context.view_layer.update()
    assert pair.exclude and s.frame_current==1 and len(bpy.data.actions)==32
    assert not bpy.data.libraries
    json.dumps(doc)
# Keep the generic mapping on rebuilt lamp meshes and the same convention
# on small flat-colour additions. Split by dominant face normal so side walls
# remain usable. These local projections may overlap within a part. The
# existing painted UV sets are authored separately and must never be reset.
mapped=[]
for obj in sorted(s.objects,key=lambda o:o.name):
    if obj.type!='MESH' or obj.data.uv_layers:continue
    if not obj.name.startswith(('SM_TJ_V1_', 'SM_TJ_Light')):continue
    mesh=obj.data
    assert mesh.users==1
    uv=mesh.uv_layers.new(name='UV_Base')
    lo=[min(v.co[i] for v in mesh.vertices) for i in range(3)]
    size=[max(max(v.co[i] for v in mesh.vertices)-lo[i],1e-7) for i in range(3)]
    for p in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(p.normal[i]))
        a,b=(axis+1)%3,(axis+2)%3
        reverse=p.normal[axis]<0
        for i in p.loop_indices:
            pt=mesh.vertices[mesh.loops[i].vertex_index].co
            u,v=(pt[a]-lo[a])/size[a],(pt[b]-lo[b])/size[b]
            uv.data[i].uv=((axis+.02+.96*(1-u if reverse else u))/3,(int(reverse)+.02+.96*v)/2)
    mesh.update()
    mapped.append(obj.name)
doc['local_projections']=mapped
s['Exterior study']='H01-V1 / '+tag+' / '+', '.join(sections)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
assert s.camera.name=='Review • Eye'
doc.update(objects=len(s.objects),actions=len(bpy.data.actions))
bpy.ops.wm.save_as_mainfile(filepath=str(model),compress=True,relative_remap=False)
assert sha(src)==digest==sha(project/'Tejas-Mk1.blend')
doc.update(sha256=sha(model))
record.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
print('SAVED',tag,doc['sha256'],model,flush=True)
