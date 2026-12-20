"""Audit the two saved glazing materials and their active paths.
Load both copies in an isolated Blender process. Produce only JSON.
"""
from pathlib import Path
import bpy,hashlib,json
from math import isclose
root=Path('production/evidence')
folder=lambda i:root/f'mac-visual-r{i}'
src=lambda i:folder(i)/f'Tejas-Mk1-visual-r{i}.blend'
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def serial(v):
    return json.dumps(v,sort_keys=True,ensure_ascii=False).encode()
def fingerprint(v):
    return hashlib.sha256(serial(v)).hexdigest()
def scalar(v):
    if isinstance(v,(bool,float,int,str)) or v is None:return v
    if hasattr(v,'name'):return v.name
    return list(v)
def defaults(sockets):
    return [[p.identifier,p.bl_idname,p.enabled,scalar(getattr(p,'default_value',None))]for p in sockets]
def describe(n):
    extras=['operation','data_type','clamp_factor','clamp_result','distribution','subsurface_method',
            'use_clamp','is_active_output','interpolation_type','interpolation','extension','uv_map',
            'object','image','layer_name','target','blend_type','vector_type','transform_space','space']
    return dict(kind=n.bl_idname,label=n.label,muted=n.mute,inputs=defaults(n.inputs),outputs=defaults(n.outputs),
                options={k:scalar(getattr(n,k))for k in extras if hasattr(n,k)})
def step(p,idx=0):
    assert len(p.links)==1 and p.links[idx].is_valid and not p.links[idx].is_muted
    return p.links[idx].from_node
def inspect(i):
    assert bpy.app.background
    fn=src(i);f=digest(fn)
    assert f==read(folder(i)/'reopen.json')['sha256']==read(folder(i)/'study.json')['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(fn.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert s.frame_current==1 and s['Mac study']==folder(i).name
    graphs={};meta={}
    for key,part in [('fixed','SM_TJ_Screen'),('hood','SM_TJ_Canopy')]:
        o=s.objects[part];mat=o.material_slots[0].material
        tree=mat.node_tree
        nodes={n.name:describe(n)for n in tree.nodes}
        links=sorted([[l.from_node.name,l.from_socket.identifier,l.to_node.name,
                       l.to_socket.identifier,l.is_valid,l.is_muted]for l in tree.links])
        graphs[key]=(nodes,links)
        meta[key]=dict(material=mat.name,object=part,users=mat.users,nodes=len(nodes),links=len(links),
                       network=fingerprint(graphs[key]))
    assert mat.users==1
    out=tree.get_output_node('CYCLES')
    paint=step(out.inputs['Surface'])
    assert paint.label=='Paint on moving sheet'
    mix=step(paint.inputs[1])
    assert mix.type=='MIX_SHADER'and step(mix.inputs[1]).label=='Neutral tint'
    spec=step(mix.inputs[2])
    assert spec.label=='Sky reflection' and not spec.mute
    mask=step(step(mix.inputs[0]).inputs[0])
    assert mask.label=='Inward glass near seat' and not mask.mute and mask.operation=='MULTIPLY'
    assert mask.inputs[1].links[0].from_socket.name=='Backfacing'
    port=spec.inputs['Roughness']
    assert abs(port.default_value-.163)<1.e-6
    screen=step(mask.inputs[0])
    assert screen.label=='Seated view only' and step(screen.inputs[0]).label=='Distance to study eye'
    assert [round(p.default_value,4)for p in screen.inputs[1:5]]==[.12,.30,1.,0.]
    if i==42:assert not port.is_linked
    else:
        opt=step(port)
        assert opt.label==opt.name=='Cabin reflection roughness'and opt.data_type=='FLOAT'
        assert not opt.mute and step(opt.inputs[0])==mask
        assert port.links[0].from_socket==opt.outputs[0]and opt.inputs[0].links[0].from_socket==mask.outputs[0]
        assert not any(p.is_linked for p in opt.inputs[1:])
        assert all(isclose(p.default_value,v,abs_tol=1.e-6) for p,v in zip(opt.inputs[2:4],[.163,.046]))
    meta.update(sha256=f,eye=list(s.camera.location),clips=[s.camera.data.clip_start,s.camera.data.clip_end])
    return graphs,meta
a,x=inspect(42)
b,y=inspect(43)
assert x['fixed']==y['fixed']and x['eye']==y['eye']and x['clips']==y['clips']
assert x['sha256']==read(folder(43)/'study.json')['direct_parent_sha256']
assert a['fixed']==b['fixed']
name='Cabin reflection roughness'
bn,bl=b['hood']
added=bn.pop(name)
edges=[l for l in bl if name in [l[0],l[2]]]
assert len(edges)==2 and (bn,[l for l in bl if l not in edges])==a['hood']
assert all(meta['sha256']==digest(src(i))for i,meta in zip([42,43],[x,y]))
result=dict(script=digest(Path(__file__)),before=x,after=y,fixed_glass_graph_matches=True,
    paths='Cycles surface → crown mix → transparent / reflection mix → Sky reflection roughness',
    added=dict(label=name,kind=added['kind'],links=edges,outer=.163,inward_near_eye=.046,
               factor='Same backfacing × distance mask as the existing reflection weight'),
    existing_nodes_defaults_and_links_match=True,
    limits='Compares node types, selected options, socket defaults and edges in the two active materials. No runtime shader or optical measurement.')
out=folder(43)/'glazing-check.json'
out.write_text(json.dumps(result,indent=1,ensure_ascii=False)+'\n')
print('Verified',x['hood'],y['hood'])
