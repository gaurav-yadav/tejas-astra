"""Incremental Mac artwork in background Blender. No changes to the open source.
-- 02 trial NAME runs r02/pass_art.py on the exact parent in a fresh scratch folder.
-- 02 verify     checks a reopened trial or selected candidate.
-- 02 select     copies the verified trial into empty evidence paths.
The next pass uses its own number and parent digest. All visual decisions are separate.
"""
from pathlib import Path
import hashlib, json, re, shutil, sys
import bpy
import numpy as np

root=Path.cwd()
here=root/'production/flight/visual'
code,mode,*args=sys.argv[sys.argv.index('--')+1:]
assert bpy.app.background and re.fullmatch(r'\d\d',code) and 2<=int(code)<=10
source=Path(bpy.data.filepath)
s=bpy.context.scene
master=root/'Tejas-Mk1.blend'
master_sha='c22b597727600a9d73368fd9ebe55ef19679a5386745e100ab890b7847ba04c3'
ev=root/'production/evidence'
rev='mac-visual-r'+code
prefix='Tejas-Mk1-visual-r'
dest=ev/rev
work=root/'.research'/rev/'work'
name=prefix+code+'.blend'
prior='%02d'%(int(code)-1)
parent=ev/('mac-visual-r'+prior)/(prefix+prior+'.blend')
art=here/('r'+code)
sys.path[:0]=[str(art),str(here)]
import pass_art
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def hashdata(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def record(path):
    return json.loads(path.read_text())
def write(path,data):
    with path.open('x') as f:
        json.dump(data,f,indent=2,ensure_ascii=False)
        f.write('\n')
def guard():
    assert sha(master)==master_sha==record(ev/'P5-r04/study.json')['sha256']
    assert sha(parent)==pass_art.PARENT==record(parent.parent/'study.json')['sha256']
    assert s.objects['TJ • Root']['revision']=='P5-r04' and s.camera.name=='Review • Eye'
    assert (s.frame_current,s.frame_start,s.frame_end)==(1,1,601)
    assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=True,packed=False,local=True)
def scripts():
    return {str(p.relative_to(root)):sha(p) for p in [here/'finish_branch.py',here/'parts.py',*sorted(art.glob('*.py'))]}
def update(h,seq,key,size,dtype='f'):
    a=np.empty(len(seq)*size,dtype=dtype)
    seq.foreach_get(key,a)
    h.update(a.tobytes())
def state():
    guard()
    objects, shapes, slots, curves, uvs, actions={}, {}, {}, {}, {}, {}
    for o in sorted(s.objects,key=lambda x:x.name):
        objects[o.name]=[o.type, o.parent.name if o.parent else None,o.hide_render,o.hide_viewport,
                         [round(i,6) for row in o.matrix_world for i in row],
                         [(m.name,m.type) for m in o.modifiers]]
        slots[o.name]=[m.material.name if m.material else None for m in o.material_slots]
        m=o.data
        if o.type=='MESH':
            h=hashlib.sha256()
            for seq,key,n,t in [(m.vertices,'co',3,'f'),(m.edges,'vertices',2,'i'),
                    (m.loops,'vertex_index',1,'i'),(m.polygons,'material_index',1,'i'),
                    (m.polygons,'loop_start',1,'i'),(m.corner_normals,'vector',3,'f')]:
                update(h,seq,key,n,t)
            shapes[o.name]=h.hexdigest()
            for l in m.uv_layers:
                u=hashlib.sha256()
                update(u,l.data,'uv',2)
                uvs[o.name+' / '+l.name]=u.hexdigest()
        elif o.type=='CURVE':
            curves[o.name]=hashdata([m.bevel_depth,m.bevel_resolution,
                [[sp.type,sp.use_cyclic_u,[(list(p.co),p.radius) for p in sp.points],
                  [(list(p.co),list(p.handle_left),list(p.handle_right)) for p in sp.bezier_points]]
                 for sp in m.splines]])
    for a in bpy.data.actions:
        actions[a.name]=[[f.data_path,f.array_index,[(list(pt.co),pt.interpolation,
            list(pt.handle_left),list(pt.handle_right)) for pt in f.keyframe_points]]
            for layer in a.layers for strip in layer.strips for bag in strip.channelbags for f in bag.fcurves]
    return dict(objects=objects,shapes=shapes,curves=curves,uvs=uvs,slots=slots,
        eyes=[list(s.camera.location),list(s.camera.rotation_euler),s.camera.data.angle_x,s.camera.data.clip_start],
        lighting=[s.world.name,s.view_settings.exposure,s.view_settings.view_transform,s.view_settings.look,s.render.engine,
                  sorted((o.name,o.data.energy,list(o.data.color))for o in s.objects if o.type=='LIGHT')],
        actions={n:hashdata(a)for n,a in actions.items()},
        packed={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file})
def diff(old,cur):
    delta={}
    for k in old:
        a,b=old[k],cur[k]
        if k in ['actions','eyes','lighting','curves']:
            assert a==b,k
            continue
        assert a.keys()<=b.keys(),[k,sorted(a.keys()-b.keys())]
        changed=sorted(n for n in a if a[n]!=b[n])
        if k in ['objects','packed','uvs']:assert not changed,(k,changed)
        delta[k]=dict(new=sorted(b.keys()-a.keys()),changed=changed)
    return delta
def digests(values):
    return {k:hashdata(v) for k,v in values.items()}
guard()
if mode=='trial':
    assert source==parent and len(args)==1 and re.fullmatch('[a-z0-9]+',args[0])
    assert s['Mac study']==parent.parent.name
    folder=work/args[0]
    assert not folder.exists()
    a=state()
    recipe=scripts()
    edits=pass_art.apply()
    bpy.context.view_layer.update()
    s['Mac study']=rev
    note=bpy.data.texts['MAC • Seated review']
    note.from_string(note.as_string().replace('TEJAS   /   '+parent.parent.name,'TEJAS   /   '+rev)+
            '\n'+rev+' · '+pass_art.SCOPE+'\nStatic test pictures. Visual estimates only. See production/evidence/'+rev+'/review.md\n')
    b=state()
    delta=diff(a,b)
    assert scripts()==recipe
    folder.mkdir(parents=True)
    f=folder/name
    bpy.ops.wm.save_as_mainfile(filepath=str(f),copy=True,compress=True,relative_remap=False)
    write(folder/'study.json',dict(revision=rev,file=f.name,sha256=sha(f),
        direct_parent=str(parent.relative_to(root)),direct_parent_sha256=pass_art.PARENT,
        accepted_master=master.name,accepted_master_sha256=master_sha,blender=bpy.app.version_string,
        scope=pass_art.SCOPE,changes=edits,delta=delta,scripts=recipe,before=digests(a),after=digests(b),
        new_data_maps={k:b['packed'][k] for k in delta['packed']['new']}))
    print('Trial',f,sha(f),len(b['objects']),'objects',len(b['actions']),'actions',len(b['packed']),'packed')
    print('Edited meshes',delta['shapes']['changed'])
else:
    assert mode in ['verify','select'] and not args and source.name==name
    folder=source.parent
    assert folder==dest or folder.parent==work
    info=record(folder/'study.json')
    assert info['sha256']==sha(source) and s['Mac study']==rev and info['direct_parent_sha256']==sha(parent)
    assert info['accepted_master_sha256']==master_sha
    a=state()
    sig=digests(a)
    assert info['after']==sig,[k for k,v in sig.items()if v!=info['after'][k]]
    print('REOPENED',sha(source),'objects',len(a['objects']),'packed',len(a['packed']),'actions',len(a['actions']))
    if mode=='select':
        assert folder.parent==work and info['scripts']==scripts()
        assert not any((dest/k).exists()for k in [name,'study.json','reopen.json'])
        dest.mkdir(parents=True,exist_ok=True)
        for path in [name,'study.json']:
            with (folder/path).open('rb') as a1,(dest/path).open('xb') as a2:
                shutil.copyfileobj(a1,a2)
            assert sha(folder/path)==sha(dest/path)
    if folder==dest and not (dest/'reopen.json').exists():
        write(dest/'reopen.json',dict(sha256=sha(source),direct_parent_sha256=sha(parent),
            master_sha256=sha(master),frame=s.frame_current,objects=len(a['objects']),verified=sig,
            actions=len(a['actions']),packed=a['packed'],external_dependencies=[],tank_pair='excluded'))
guard()
