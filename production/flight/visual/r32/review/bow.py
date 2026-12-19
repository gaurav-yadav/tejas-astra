"""Read-only evaluation of the two canopy finishes at 25, 49, 73, 109 and 145.
Material assignments and rigid motion in Blender only."""
from pathlib import Path
from collections import Counter
import bpy,hashlib,json,sys
import numpy as np
p=Path(bpy.data.filepath)
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda name:json.loads(p.with_name(name+'.json').read_text())
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import pass_art as a
info=read('study')
s=bpy.context.scene
assert bpy.app.background and info['revision']=='mac-visual-r32'
assert info['sha256']==sha(p)==read('reopen')['sha256']
assert sha(info['direct_parent'])==info['direct_parent_sha256']==a.PARENT
assert info['before']==json.loads(p.with_name('study.json').parent.parent.joinpath('mac-visual-r31/study.json').read_text())['after']
assert info['after']==read('reopen')['verified']
for k in ('objects','shapes','timeline','eyes','curves','actions','lighting'):
    assert info['before'][k]==info['after'][k]
for f,h in info['scripts'].items():assert sha(f)==h
im=bpy.data.images[a.PAINT]
assert im.packed_file and im.users==2 and list(im.size)==[2048,128]
assert len([i for i in bpy.data.images if i.packed_file])==48
assert im.colorspace_settings.name=='Non-Color'
digest=hashlib.sha256(im.packed_file.data).hexdigest()
assert info['changes']['texture']==digest
assert info['new_data_maps']=={im.name:digest}
# Confirm both masks survived packing. Count separated dark bands on
# one texture row per stripe, without inferring counts on an aircraft.
data=np.empty(len(im.pixels),np.float32)
im.pixels.foreach_get(data)
data=data.reshape(128,2048,4)
bands={}
for v in (a.VC,a.EXTERIOR):
    row=data[int(v*128),:,2]>.5
    k=int(np.count_nonzero(row & ~np.roll(row,1)))
    assert k==a.N
    bands[str(v)]=k
o=s.objects
ctl=o['CTRL_TJ_Canopy']
root=o['TJ • Root']
fixed=o[a.FIXED]
moving=o[a.HOOP]
assert fixed.parent!=ctl and moving.parent==ctl
for ob in [fixed,moving,o[a.FAST],*[o[n]for n in a.SILVER]]:
    assert not ob.animation_data
for key,index,target in [(a.FAST,1,'M_TJ_V32_InnerFixing')]+[(n,2,info['changes']['insert'])for n in a.SILVER]:
    obj=o[key]
    assert obj.parent==ctl and obj.material_slots[index].material.name==target
assert fixed.data.uv_layers.active.name!=a.UV
assert fixed.modifiers[0].material_offset==fixed.modifiers[0].material_offset_rim==1
assert fixed.material_slots[1].material.name==info['changes']['fixed']['original']
def verify(ob,uv,name):
    mat=ob.material_slots[0].material
    assert mat.name==name and mat.users==1 and not mat.animation_data and not mat.node_tree.animation_data
    nd=mat.node_tree.nodes
    tx,=[n for n in nd if n.type=='TEX_IMAGE' and n.image==im]
    assert tx.inputs['Vector'].links[0].from_node.uv_map==uv
    bs=nd['Principled BSDF']
    assert bs.inputs['Base Color'].is_linked and bs.inputs['Normal'].links[0].from_node.type=='BUMP'
    assert not bs.inputs['Emission Strength'].is_linked and bs.inputs['Emission Strength'].default_value==0
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=ev.to_mesh(preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
    try:
        slots=dict(Counter(f.material_index for f in me.polygons))
        if ob==fixed:
            assert slots=={0:40,1:122},slots
        else:assert set(slots)=={0}
        m=me.uv_layers[uv]
        p=np.array([tuple(m.data[i].uv) for f in me.polygons if f.material_index==0 for i in f.loop_indices])
        assert np.isfinite(p).all() and p[:,1].min()<a.VC<p[:,1].max()
        if ob==fixed:
            assert abs(float(np.ptp(p[:,0]))*a.N-a.M)<.001 and p[:,1].max()<a.EXTERIOR
        else:
            assert p[:,1].max()>a.EXTERIOR and np.ptp(p[:,0])>.99
        return dict(material=mat.name,uv=uv,faces_by_slot=slots,min=p.min(0).tolist(),max=p.max(0).tolist())
    finally:ev.to_mesh_clear()
finishes=[verify(fixed,a.UV,info['changes']['fixed']['material']),verify(moving,'UVMap',info['changes']['moving']['material'])]
centres={}
for f in [25,49,73,109,145]:
    s.frame_set(f)
    def centre(ob):
        pos=root.matrix_world.inverted()@ob.matrix_world
        return list(pos@((ob.data.splines[0].points[20].co.xyz) if ob.type=='CURVE' else ob.data.vertices[20].co))
    centres[f]=[centre(fixed),centre(moving)]
    assert np.allclose(centres[f][0],centres[25][0],atol=1.e-6)
assert np.allclose(centres[25],centres[145],atol=1.e-6)
assert np.linalg.norm(np.subtract(centres[25][1],centres[73][1]))>.25
assert sha(p)==info['sha256']
result=dict(source=info['sha256'],parent=a.PARENT,check=sha(__file__),texture=digest,bands=bands,
            finishes=finishes,root_relative_points=centres,
            limit='The samples confirm material usage, one stationary point, one moving point and the return. No claims about a physical seal, marking count on the real aircraft or export.')
p.with_name('bow-check.json').write_text(json.dumps(result,indent=1,ensure_ascii=False)+'\n')
print('Verified fixed and moving bow on 32',digest)
