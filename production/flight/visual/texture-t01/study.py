"""T01. Background Blender only, run on the packed r45 master for build,
then on the resulting binary for verify. All changes are shader or image data.
"""
from pathlib import Path
import hashlib, json, re, sys, bpy, numpy as np

s = bpy.context.scene
project = Path.cwd()
src = Path(bpy.data.filepath)
code = Path(__file__).resolve().parent
sys.path.insert(0, str(code))
master = project/'Tejas-Mk1.blend'
base = '4ecc6ab7d798943d5d62cf6757e0e5c3bbd5b6f4d576543ca705380c385a9d67'
mode, tag, *options = sys.argv[sys.argv.index('--')+1:]
assert bpy.app.background and re.fullmatch('[a-z][0-9]{1,2}|final', tag)
ev = project/'production/evidence'
folder = ev/'texture-t01' if tag=='final' else project/'.research/texture-t01'/tag
target = folder/'Tejas-Mk1-texture-t01.blend'
read = lambda p:json.loads(p.read_text())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def hashdata(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def write(p,d):
    if p.exists():
        assert p.name=='reopen.json' and read(p)==d,p
    else:
        p.write_text(json.dumps(d, indent=1, ensure_ascii=False)+'\n')
def guard():
    assert sha(master)==base==read(ev/'mac-visual-r45/study.json')['sha256']
    assert (s.frame_start,s.frame_current,s.frame_end)==(1,1,673)
    assert not bpy.data.libraries and len(s.objects)==640 and len(bpy.data.actions)==32
    assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
# Same model, action, light and UV checks as the Mac visual studies.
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
    return dict(timeline=[s.frame_start,s.frame_end,s.render.fps,sorted((m.frame,m.name) for m in s.timeline_markers)],objects=objects,shapes=shapes,curves=curves,uvs=uvs,slots=slots,
        eyes=[list(s.camera.location),list(s.camera.rotation_euler),s.camera.data.angle_x,s.camera.data.clip_start],
        lighting=[s.world.name,s.view_settings.exposure,s.view_settings.view_transform,s.view_settings.look,s.render.engine,
                  sorted((o.name,o.data.energy,list(o.data.color))for o in s.objects if o.type=='LIGHT')],
        actions={n:hashdata(a)for n,a in actions.items()},
        packed={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file})
def report():
    data=state()
    packed=data.pop('packed')
    additions={n:v for n,v in packed.items() if n.startswith('TJ • T01 • ')}
    data['packed']={n:v for n,v in packed.items() if n not in additions}
    assert len(data['packed'])==48
    return {k:dict(count=len(v),sha256=hashdata(v)) for k,v in data.items()},additions

record=folder/'study.json'
modules=('study.py','finish.py','fields.py','hood.py','tanks.py','livery.py','gear.py','cloth.py')
recipe={p.name:sha(p) for p in sorted(code.glob('*.py')) if p.name in modules}
if mode=='build':
    import finish,livery
    assert src==master and not target.exists() and not record.exists()
    before,d=report()
    assert not d and s['Mac study']=='mac-visual-r45'
    amount,scope = (float(options[0]),options[1]) if options else (1.,'sample')
    assert 0<amount<=1 and scope in ('sample','full')
    skin=livery.select(options[2] if len(options)>2 else 'IAF-5097',initial=True)
    changed=finish.apply(amount,scope)
    s['Texture study']='T01 • service finish on r45'
    after,art=report()
    assert art and before==after
    folder.mkdir(parents=True,exist_ok=True)
    result=bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True, compress=True,
        relative_remap=False, check_existing=False)
    assert result=={'FINISHED'} and Path(bpy.data.filepath)==master and sha(master)==base
    write(record,dict(study='texture-t01',parent=base,sha256=sha(target),binary=target.name,
        blender=bpy.app.version_string,amount=amount,scope=scope,livery=skin,recipe=recipe,inherited=before,materials=changed,packed_additions=art))
elif mode=='verify':
    a=read(record)
    assert target==src and a['parent']==base and a['sha256']==sha(src)
    assert s['Texture study'].startswith('T01 ') and a['recipe']==recipe
    preserved,packed=report()
    assert a['inherited']==preserved, [n for n in preserved if a['inherited'][n]!=preserved[n]]
    assert packed==a['packed_additions']
    assert s['T01 livery']==a['livery']['skin']
    import livery
    active=livery.check(a['livery'])
    digests={hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file}
    for relative,expected in a['livery']['sources'].items():
        assert sha(livery.ART/relative)==expected and (relative.endswith('.json') or expected in digests),relative
    for n in packed:
        im=bpy.data.images[n]
        ink=n.split(' • ')[-1].split(' ')[0] in ('Trim','Livery')
        assert im.colorspace_settings.name==('sRGB' if ink else 'Non-Color') and im.users and im.packed_file
        assert im.filepath.startswith('//paint/')
        assert a['livery']['sources'][im.filepath.removeprefix('//paint/')]==packed[n]
    for name,layer in a['materials'].items():
        mat=bpy.data.materials[name]
        node=mat.node_tree.nodes[layer['group']]
        assert mat.users and abs(node.inputs['Amount'].default_value-layer['amount'])<1e-6
        for channel in ('Base Color','Roughness','Normal'):
            assert mat.node_tree.nodes['Principled BSDF'].inputs[channel].links[0].from_node==node
    write(folder/'reopen.json',dict(sha256=sha(src),parent=base,unchanged=preserved,
        packed=len(packed)+48, new_packed=packed,materials=len(a['materials']),livery=active,
        missing_external_files=[], optional_tank_pair='excluded', frame=1))
else:
    raise ValueError(mode)
print('T01',mode,tag,sha(target))
