"""Inspect the new object in the local seat at the saved pose. Surface
crossings with the fabric under the base are deliberate. Open positions
are render checks. No assumptions about real dimensions or operation.
"""
import bpy,bmesh,sys,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import pass_art as art
s=bpy.context.scene
src=Path(bpy.data.filepath)
info=json.loads(src.with_name('study.json').read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert bpy.app.background and info['revision']=='mac-visual-r36' and s.frame_current==1
assert info['sha256']==sha(src)
assert info['direct_parent_sha256']==sha(info['direct_parent'])==art.PARENT
assert info['before']==json.loads(Path(info['direct_parent']).with_name('study.json').read_text())['after']
for k,v in info['delta'].items():
    assert not v['removed'] and not v['changed']
    assert v['new']==([art.NEW]if k in ('objects','shapes','slots')else [])
root=s.objects['TJ • Root']
ob=s.objects[art.NEW]
assert ob.parent==root and not ob.modifiers and not ob.animation_data
assert not ob.hide_render and not ob.hide_viewport
for i,k in enumerate((art.BLACK,art.YELLOW)):
    m=ob.material_slots[i].material
    assert m.name==k and m.users==1 and not m.animation_data and not m.node_tree.animation_data
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    assert not p.inputs['Emission Strength'].is_linked and p.inputs['Emission Strength'].default_value==0
    assert p.inputs['Base Color'].is_linked
me=ob.data
bm=bmesh.new()
bm.from_mesh(me)
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert min(f.calc_area()for f in bm.faces)>1.e-10
bm.free()
mesh_set=info['changes']['tube_vertices']
dg=bpy.context.evaluated_depsgraph_get()
def surface(part,region=None):
    e=part.evaluated_get(dg)
    x=root.matrix_world.inverted()@e.matrix_world
    pts=[x@v.co for v in e.data.vertices]
    faces=[list(p.vertices)for p in e.data.polygons if region==None or (min(p.vertices)<mesh_set)==region]
    return BVHTree.FromPolygons(pts,faces),pts
def gap(a,b):
    x,p=a
    y,q=b
    return dict(overlap=len(x.overlap(y)),nearest_sample=min(
        min(x.find_nearest(v)[-1]for v in q),min(y.find_nearest(v)[-1]for v in p)))
tube,_=surface(ob,True)
base,_=surface(ob,False)
whole=surface(ob)
parts=['In_CushionSeam','In_ThumbRest','In_CentreGrip','In_GripCap','In_GripCrown','In_Boot','In_GripPlinth','In_BootBand']
parts+=['In_'+n+'_'+suffix for n in ['LapTab','LapEdge','ShoulderWeb']for suffix in ['L','R']]
checks={name:gap(whole,surface(s.objects['SM_TJ_'+name]))for name in parts}
cross={n:q['overlap']for n,q in checks.items()if q['overlap']}
print('intersections',cross)
assert not cross
lower=surface(s.objects['SM_TJ_Cushion'])[0]
joins=dict(cloth_to_base=len(base.overlap(lower)),cord_to_base=len(tube.overlap(base)),cord_to_cloth=len(tube.overlap(lower)))
assert joins['cloth_to_base'] and joins['cord_to_base']
rec=dict(source=sha(src),script=sha(__file__),direct_parent=art.PARENT,
    checked=checks,deliberate_joins=joins,vertices=len(me.vertices),faces=len(me.polygons),
    seat_local_bounds=[[round(min(a),6),round(max(a),6)]for a in zip(*whole[1])],
    limits='Local Blender coordinates. Sampled minimum distances use vertices against evaluated surfaces. Deliberate joins at the soft seat and the lower dark surround. No physical fit conclusion.')
if src.parent.name==info['revision']:
    assert json.loads(src.with_name('reopen.json').read_text())['verified']==info['after']
    src.with_name('seat-check.json').write_text(json.dumps(rec,indent=1)+'\n')
print('joins',joins,'nearest',min((v['nearest_sample'],k)for k,v in checks.items()))
