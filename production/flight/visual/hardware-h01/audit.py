"""Run in a separate Blender process on the saved master, then on a saved
branch. Do not save Blender data or modify views. Raw mesh checks are a
safeguard for the study and say nothing about accuracy against photographs.
"""
from pathlib import Path
import bpy,bmesh,hashlib,json,re,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hardware import root,scene as s,scratch,art,prefix,sha,master,parent_sha

def sig(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

def feed(h,seq,key,n,kind='f'):
    a=np.empty(n*len(seq),dtype=kind)
    seq.foreach_get(key,a)
    if kind=='f':assert np.all(np.isfinite(a))
    h.update(a.tobytes())

def digest(mesh):
    v=hashlib.sha256()
    for seq,attr,size,kind in [(mesh.vertices,'co',3,'f'),(mesh.edges,'vertices',2,'i'),
            (mesh.loops,'vertex_index',1,'i'),(mesh.polygons,'material_index',1,'i'),
            (mesh.polygons,'loop_start',1,'i'),(mesh.corner_normals,'vector',3,'f')]:
        feed(v,seq,attr,size,kind)
    return v.hexdigest()

def uv_data(l):
    h=hashlib.sha256()
    feed(h,l.data,'uv',2)
    return h.hexdigest()

def curve(c):
    return sig([c.bevel_depth,c.bevel_resolution,[[p.type,p.use_cyclic_u,
        [[list(v.co),v.radius]for v in p.points],
        [[list(v.co),list(v.handle_left),list(v.handle_right)] for v in p.bezier_points]]
        for p in c.splines]])

def frames(a):
    return sig([[f.data_path,f.array_index,f.extrapolation,
                [(list(pt.co),pt.interpolation,list(pt.handle_left),list(pt.handle_right))
                 for pt in f.keyframe_points]] for l in a.layers for t in l.strips
                 for bag in t.channelbags for f in bag.fcurves])

def topology(o):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    # Check each closed island, including screw recesses. The origin is local.
    bad=sum(not e.is_manifold for e in bm.edges)
    wrong=sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
    bare=sum(not v.link_edges for v in bm.verts)
    collapse=sum(f.calc_area()<=1e-17 for f in bm.faces)
    bm.faces.ensure_lookup_table()
    seen=set()
    shells=0
    for v in bm.verts:
        if v.index in seen:continue
        shells+=1
        stack=[v]
        while stack:
            q=stack.pop()
            if q.index in seen:continue
            seen.add(q.index)
            for e in q.link_edges:
                other=e.other_vert(q)
                if other.index not in seen:stack.append(other)
    result=dict(vertices=len(bm.verts),polygons=len(bm.faces),triangles=sum(len(f.verts)-2 for f in bm.faces),
                islands=shells,nonmanifold_edges=bad,inconsistent_winding=wrong,
                isolated_vertices=bare,zero_area_faces=collapse,positive_volume=bm.calc_volume(signed=True)>0.,
                visible=not(o.hide_render or o.hide_viewport))
    bm.free()
    return result

retired={'SM_TJ_'+key for key in (
    'In_EndCaps_centre','In_EndCaps_left','In_EndCaps_right','In_KeyCollars',
    'In_KeyMarks','In_KeypadButtons','In_Keys_centre','In_Keys_left',
    'In_Keys_right','SkinBreak1_R')}
edits={'SM_TJ_In_'+key for key in (
    'EndCaps_left','Frame_centre','Frame_left','Frame_right','KeyCollars','KeyMarks',
    'KeypadButtons','KeypadHousing','Keys_left','LowerBead','ShoulderKeys_L',
    'WindowStrip_L','WindowStrip_R')}

def survey(src):
    state=dict(source=sha(src),objects={},visibility={},geometry={},uv={},materials={},lighting={},topology={})
    for ob in sorted(s.objects,key=lambda x:x.name):
        name=ob.name
        # Objects disabled in the dependency graph report an unevaluated
        # identity matrix on reload. Recompose these static, root-parented
        # replacements so their original transforms are still checked.
        matrix=ob.matrix_world
        if ob.hide_viewport and name in retired:
            assert ob.parent==root and not ob.constraints and not ob.animation_data
            matrix=root.matrix_world@ob.matrix_parent_inverse@ob.matrix_basis
        state['objects'][name]=[ob.type,ob.parent.name if ob.parent else None,
                  [round(v,6)for r in matrix for v in r],
                  [[m.name,m.type]for m in ob.modifiers]]
        state['visibility'][name]=[ob.hide_render,ob.hide_viewport]
        state['materials'][name]=[a.material.name if a.material else None for a in ob.material_slots]
        m=ob.data
        if ob.type=='MESH':
            state['geometry'][name]=digest(m)
            for layer in m.uv_layers:
                state['uv'][name+' / '+layer.name]=uv_data(layer)
            if name.startswith(prefix):state['topology'][name]=topology(ob)
        elif ob.type=='CURVE':
            state['geometry'][name]=curve(m)
        elif ob.type=='LIGHT':
            state['lighting'][name]=[m.type,m.energy,list(m.color)]
    state['lighting']['scene']=[s.camera.name,s.camera.data.angle_x,s.camera.data.clip_start,
          s.world.name,s.view_settings.exposure,s.view_settings.view_transform,s.view_settings.look,s.render.engine]
    state['actions']={a.name:frames(a)for a in bpy.data.actions}
    state['timeline']=[s.frame_start,s.frame_current,s.frame_end,s.render.fps,
                       sorted([m.frame,m.name]for m in s.timeline_markers)]
    state['packed']={i.name:hashlib.sha256(i.packed_file.data).hexdigest()for i in bpy.data.images if i.packed_file}
    state['films']={}
    for side in ['left','centre','right']:
        m=s.objects['SM_TJ_In_Display_'+side].material_slots[0].material
        tree=m.node_tree
        n=tree.nodes['Study 02 • Film']
        state['films'][side]=[tree.animation_data.action.name,n.image.name,
          n.inputs[0].links[0].from_node.name,list(tree.nodes['Study 02 • Frame size'].inputs[1].default_value),
          list(tree.nodes['Study 02 • Offset'].inputs[1].default_value)]
    return state

def changed(a,b):
    return sorted(k for k in a if k not in b or a[k]!=b[k])

def compare(a,b):
    report={'r45':a['source'],'branch':b['source'],'source_objects':len(a['objects']),
            'branch_objects':len(b['objects']),'timeline':b['timeline'][:4]}
    for key in ['objects','geometry','materials','visibility','uv','lighting','actions','films','packed']:
        report[key]=dict(original=len(a[key]),changed=changed(a[key],b[key]),
                         added=sorted(set(b[key])-set(a[key])),signature=sig(b[key]))
    report['identical_timeline']=a['timeline']==b['timeline']
    new=b['topology']
    visible=[v for v in new.values() if v['visible']]
    report['visible_additions']={k:sum(v[k] for v in visible) for k in
               ('triangles','vertices','islands','nonmanifold_edges','inconsistent_winding','isolated_vertices','zero_area_faces')}
    report['bad_new_meshes']=[k for k,v in new.items() if not v['positive_volume'] or any(v[p]for p in
                        ('nonmanifold_edges','inconsistent_winding','isolated_vertices','zero_area_faces'))]
    report['matched_masks']={k:sha(art/k.removeprefix(prefix))==b['packed'][k] for k in report['packed']['added']}
    return report

def inspect():
    src=Path(bpy.data.filepath)
    assert bpy.app.background and sha(master)==parent_sha
    assert not bpy.data.libraries and (s.frame_start,s.frame_current,s.frame_end)==(1,1,673)
    assert s['Mac study']=='mac-visual-r45' and len(bpy.data.actions)==32
    assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
    name=sys.argv[sys.argv.index('--')+1]
    assert re.fullmatch('[a-z0-9-]+',name)
    target=scratch/'audit'
    target.mkdir(parents=True,exist_ok=True)
    def save(file,obj):
        data=json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=1)+'\n'
        p=target/(file+'.json')
        assert not p.exists() or p.read_text()==data
        if not p.exists():p.write_text(data)
    state=survey(src)
    if src==master:
        assert name=='master' and len(state['objects'])==640 and len(state['packed'])==48
        save(name,state)
        return
    assert s['Hardware study'].startswith('H01')
    save(name,state)
    base=json.loads((target/'master.json').read_text())
    assert base['source']==parent_sha
    report=compare(base,state)
    save('compare-'+name,report)
    print('New visible geometry',report['visible_additions'])
    print('Inspect',report['bad_new_meshes'])
    print('Original packed files changed',report['packed']['changed'])
    print('Original geometry touched',report['geometry']['changed'])
    for field in ('objects','lighting','actions','films'):
        assert not report[field]['changed'],field
    assert report['identical_timeline']
    assert all(k.startswith(prefix) for k in report['objects']['added'])
    assert not report['packed']['changed'] and not report['bad_new_meshes']
    assert all(report['matched_masks'].values())
    assert set(report['visibility']['changed'])==retired
    assert set(report['geometry']['changed'])==edits
    assert not any(item.split(' / ')[0] not in edits for item in report['uv']['changed'])

inspect()
