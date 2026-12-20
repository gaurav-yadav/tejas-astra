"""Read the selected r06 study and check its actual saved surface and node data."""
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import bpy,hashlib,json,sys
src=Path(bpy.data.filepath)
root=Path.cwd()
assert bpy.app.background and src.is_relative_to(root) and src.stem.endswith('visual-r06')
sys.path.insert(0,str(Path(__file__).parent/'r06'))
import handling
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
study=json.loads((src.parent/'study.json').read_text())
assert study['sha256']==sha(src) and study['direct_parent_sha256']==sha(root/study['direct_parent'])
s=bpy.context.scene
assert s.frame_current==1
result={'sha256':sha(src),'direct_parent_sha256':study['direct_parent_sha256'],'script':sha(__file__),
        'scope':'Art samples in local object space on frame 1. Tiny distances are model coordinates. Projected ribbons have free boundaries.'}
checks={}
for label,settings in study['changes']['handling'].items():
    for name,data in settings['part_attributes'].items():
        obj=s.objects['SM_TJ_'+name]
        assert any(k.material.name==label for k in obj.material_slots)
        checks[name]=handling.reader(obj)
        assert checks[name]==data
result['weight_fields']=checks
for side,val in study['changes']['glass'].items():
    nodes=bpy.data.materials['M_TJ_Study_Display_'+side].node_tree.nodes
    mix=nodes['V06 · Glass share']
    assert nodes['Material Output'].inputs[0].links[0].from_node==mix
    assert nodes['Test preset'].image.name==val['image']
    assert abs(mix.inputs[0].default_value-val['glass'])<1.e-6
    assert nodes['Emission'].inputs[0].links[0].from_node==nodes['Test preset']
    assert mix.inputs[1].links[0].from_node==nodes['Emission']
result['glass_shares']={k:t['glass'] for k,t in study['changes']['glass'].items()}
dg=bpy.context.evaluated_depsgraph_get()
inv=s.objects['TJ • Root'].matrix_world.inverted()
o=s.objects['SM_TJ_Body'].evaluated_get(dg)
T=inv@o.matrix_world
m=o.to_mesh()
m.calc_loop_triangles()
tree=BVHTree.FromPolygons([T@v.co for v in m.vertices],[p.vertices[:]for p in m.loop_triangles],all_triangles=True)
o.to_mesh_clear()
strips={}
for n in study['delta']['shapes']['changed']:
    assert n.startswith(('SM_TJ_AftSeam','SM_TJ_RearMark'))
    sg=1 if n.endswith('_L')else -1
    o=s.objects[n].evaluated_get(dg)
    a=inv@o.matrix_world
    m=o.to_mesh()
    m.calc_loop_triangles()
    samples=[]
    first={}
    for tri in m.loop_triangles:
        vs=[a@m.vertices[j].co for j in tri.vertices]
        for i in range(7):
            for j in range(7-i):
                p=(vs[0]*i+vs[1]*j+vs[2]*(6-i-j))/6
                h=tree.ray_cast(V((p.x,2.*sg,p.z)),V((0.,-sg,0.)),1.98)[0]
                assert h is not None
                samples.append(sg*(p.y-h.y))
        p=sum(vs,V())/3
        target=s.ray_cast(dg,inv.inverted()@V((p.x,2.*sg,p.z)),inv.inverted().to_3x3()@V((0,-sg,0)),distance=2.)[4]
        key=target.name if target else 'MISS'
        first[key]=first.get(key,0)+1
    strips[n]=dict(count=len(samples),below=sum(q<0 for q in samples),
            minimum_gap=min(samples),maximum_gap=max(samples),directly_visible=first.get(n,0),first_surfaces=first)
    o.to_mesh_clear()
result['projected_strips']=strips
print('SURFACE',len(strips),'min/max',min(v['minimum_gap']for v in strips.values()),max(v['maximum_gap']for v in strips.values()),'hidden',[(k,v['first_surfaces'])for k,v in strips.items()if v['directly_visible']!=24])
print('RUB MAPS',len(checks),'LIGHT TEST',result['glass_shares'])
assert len(strips)==16 and sha(src)==study['sha256']
with (src.parent/'wear.json').open('x')as f:
    json.dump(result,f,indent=2)
    f.write('\n')
