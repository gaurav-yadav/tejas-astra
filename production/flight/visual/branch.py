"""Checkpoint 01. Run offline with cockpit r04 open and -- trial NAME.
Reopen that trial in a fresh process with -- verify. With -- select, verify
again and copy those exact bytes to the empty candidate location. No overwrite.
"""
from pathlib import Path
import hashlib, json, re, shutil, sys
import bpy
import numpy as np
root = Path.cwd()
here = root / 'production/flight/visual'
sys.path.insert(0, str(here))
import cabin, gear, skin

master = root / 'Tejas-Mk1.blend'
parent = root / 'production/evidence/mac-cockpit-r04/Tejas-Mk1-cockpit-r04.blend'
result = root / 'production/evidence/mac-visual-r01'
work = root / '.research/mac-visual-r01/work'
revision = result.name
filename = 'Tejas-Mk1-visual-r01.blend'
active = Path(bpy.data.filepath)
s = bpy.context.scene
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def record(f):
    return json.loads(f.read_text())
def write(f, data):
    with f.open('x') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')
def lineage():
    assert bpy.app.background
    assert sha(parent) == record(parent.parent/'study.json')['sha256'] == 'a0ac57f81fc8da9f5ea6333de5decaa6e5e8517f73db2e457972757848294b17'
    assert sha(master) == record(root/'production/evidence/P5-r04/study.json')['sha256'] == 'c22b597727600a9d73368fd9ebe55ef19679a5386745e100ab890b7847ba04c3'
def scripts():
    return {n+'.py':sha(here/(n+'.py')) for n in ['branch','cabin','gear','skin']}
def checksum(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
def mesh_hash(target, collection, key, count, dtype='f'):
    a = np.empty(len(collection)*count, dtype=dtype)
    collection.foreach_get(key,a)
    target.update(a.tobytes())

def invariant():
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=True, packed=False, local=True)
    assert s.objects['TJ • Root']['revision']=='P5-r04'
    assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude
    assert (s.frame_current,s.frame_start,s.frame_end) == (1,1,601)
    assert s.camera.name == 'Review • Eye'
    mesh = hashlib.sha256()
    uvs = hashlib.sha256()
    curves, objects, actions = {}, {}, {}
    for o in sorted(s.objects,key=lambda o:o.name):
        objects[o.name] = [o.type, o.parent.name if o.parent else None, o.hide_render,
                           [round(v,6) for row in o.matrix_world for v in row]]
        if o.type == 'MESH':
            m = o.data
            mesh.update(o.name.encode())
            for attr,field,k,typ in [('vertices','co',3,'f'),('edges','vertices',2,'i'),
                ('loops','vertex_index',1,'i'),('polygons','material_index',1,'i'),
                ('polygons','loop_start',1,'i'),('corner_normals','vector',3,'f')]:
                mesh_hash(mesh,getattr(m,attr),field,k,typ)
            for layer in m.uv_layers:
                uvs.update((o.name+' '+layer.name).encode())
                mesh_hash(uvs,layer.data,'uv',2)
        if o.type == 'CURVE':
            curves[o.name] = [o.data.bevel_depth,o.data.bevel_resolution,
                [[sp.type,sp.use_cyclic_u,[(list(p.co),p.radius) for p in sp.points],
                  [(list(p.co),list(p.handle_left),list(p.handle_right)) for p in sp.bezier_points]]
                 for sp in o.data.splines]]
    for a in bpy.data.actions:
        actions[a.name] = [[f.data_path,f.array_index,[(list(pt.co),pt.interpolation,
              list(pt.handle_left),list(pt.handle_right)) for pt in f.keyframe_points]]
              for layer in a.layers for strip in layer.strips for bag in strip.channelbags for f in bag.fcurves]
    return dict(objects=len(objects), objects_frame_1=checksum(objects), mesh_and_normals=mesh.hexdigest(),
        curves=checksum(curves), uv=uvs.hexdigest(), actions=len(actions), keyframes=checksum(actions),
        eye=[*s.camera.location], horizontal_angle=s.camera.data.angle_x, frame_range=[s.frame_start,s.frame_end],
        world=s.world.name, exposure=s.view_settings.exposure, render_engine=s.render.engine,
        packed={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file})

def assignments():
    return {o.name+':'+str(i):slot.material.name for o in s.objects
            for i,slot in enumerate(o.material_slots) if slot.material}

def check(inherited, original):
    mismatches = sorted(k for k,v in original.items() if inherited.get(k)!=v)
    assert not mismatches, mismatches

lineage()
mode,*params = sys.argv[sys.argv.index('--')+1:]
if mode=='trial':
    assert active==parent and len(params)==1 and re.fullmatch('[a-z0-9]+',params[0])
    dest = work/params[0]
    file = dest/filename
    assert not dest.exists()
    orig = invariant()
    assert len(orig['packed']) == 11
    slots = assignments()
    changes = dict(cockpit=cabin.apply(),gear=gear.apply()['changed'],skin=skin.apply()['materials'])
    names = sorted(name for c in changes.values() for name in c)
    assert len(names)==len(set(names))
    current = assignments()
    assert current.keys()==slots.keys()
    replaced = {k:[v,current[k]] for k,v in slots.items() if current[k]!=v}
    assert all(pair[1] in names for pair in replaced.values())
    users = {n:sorted(k.split(':')[0] for k,v in current.items() if v==n) for n in names}
    s['Mac study'] = revision
    text = bpy.data.texts['MAC • Seated review']
    text.from_string(text.as_string().replace('TEJAS   /   mac-cockpit-r04','TEJAS   /   mac-visual-r01     from mac-cockpit-r04')+
        '\nMac visual r01 · Finish samples on cockpit r04. The three displays retain static TEST DATA.\n'
        'See production/evidence/mac-visual-r01/review.html for the lighting comparisons.\n')
    bpy.context.view_layer.update()
    now = invariant()
    added = {k:v for k,v in now['packed'].items() if k not in orig['packed']}
    assert set(added)=={'TJ • Fuselage sheen','TJ • Cheeks sheen','TJ • Main face relief',
                        'TJ • Bezel borders'}
    assert {k:v for k,v in now['packed'].items() if k not in added} == orig['packed']
    check({**now,'packed':orig['packed']},orig)
    dest.mkdir(parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,copy=True,relative_remap=False)
    write(dest/'study.json',dict(revision=revision, file=file.name, sha256=sha(file),
          direct_parent=str(parent.relative_to(root)), direct_parent_sha256=sha(parent),
          accepted_master=master.name, accepted_master_sha256=sha(master), blender=bpy.app.version_string,
          scope='Finish samples only. Provisional artist values. Static test images. No operational claims.',
          changes=changes, assignment_changes=replaced, users=users, scripts=scripts(),
          material_slots=checksum(current), inherited=orig, new_data_maps=added))
    print('SAVED',file,sha(file),'material edits',len(names),'isolated slots',len(replaced))
else:
    assert mode in {'verify','select'} and not params and active.name==filename
    dest=active.parent
    assert dest.parent==work or dest==result
    info=record(dest/'study.json')
    assert sha(active)==info['sha256'] and info['direct_parent_sha256']==sha(parent)
    assert info['accepted_master_sha256']==sha(master)
    assert s['Mac study']==revision and checksum(assignments())==info['material_slots']
    state=invariant()
    inherited=info['inherited']
    check(state,{**inherited,'packed':{**inherited['packed'],**info['new_data_maps']}})
    for key in info['new_data_maps']:
        img=bpy.data.images[key]
        assert img.colorspace_settings.name=='Non-Color' and img.packed_file
        if key.endswith('sheen'):assert abs(img.pixels[0]-128/255)<.004, (key,img.pixels[0])
    assert set(info['users']).issubset(bpy.data.materials.keys())
    print('REOPENED',sha(active),'inherited checks',list(state))
    if mode=='select':
        assert dest.parent==work and info['scripts']==scripts()
        assert all(not (result/n).exists() for n in [filename,'study.json','reopen.json'])
        result.mkdir(exist_ok=True)
        for n in [filename,'study.json']:
            shutil.copyfile(dest/n,result/n)
            assert sha(dest/n)==sha(result/n)
    elif dest==result:
        write(result/'reopen.json',dict(file=active.name,sha256=sha(active),verified_inherited=list(state),
               slot_hash=checksum(assignments()),packed_images=len(state['packed']),
               external_dependencies=[],tank_pair='excluded',frame=1))
lineage()
