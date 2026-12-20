"""Reopen 18. Check the dedicated UV against the model and read the actual
packed texture, including the clear margins and the number of strokes. This
is a placement check of an art choice. It cannot establish real dimensions.
"""
from pathlib import Path
import bpy,hashlib,json
import numpy as np
s=bpy.context.scene
file=Path(bpy.data.filepath)
sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
doc=json.loads(file.with_name('study.json').read_text())
assert bpy.app.background and doc['sha256']==sha(file) and sha(doc['direct_parent'])==doc['direct_parent_sha256']
a=doc['changes']
assert s.frame_current==1
glass=s.objects['SM_TJ_Canopy']
fixed=s.objects['SM_TJ_Screen']
ctrl=s.objects['CTRL_TJ_Canopy']
root=s.objects['TJ • Root']
assert glass.parent==ctrl and fixed.parent==root
assert fixed.material_slots[0].material.name=='M_TJ_Study_Optical'
m=glass.material_slots[0].material
assert m.name==a['moving_glass'] and m.users==1
nodes=m.node_tree.nodes
uv=next(n for n in nodes if n.type=='UVMAP' and n.uv_map==a['uv'])
tex=next(n for n in nodes if n.type=='TEX_IMAGE' and n.image.name==a['pack'])
assert tex.inputs['Vector'].links[0].from_node==uv and tex.extension=='EXTEND'
assert nodes['Mix'].inputs[3].name=='B' and nodes['Mix'].inputs[3].is_linked
assert nodes['Mix'].inputs[3].links[0].from_node.label=='Inside gloss at a slant'
output=nodes['Material Output'].inputs['Surface'].links[0].from_node
assert output.type=='MIX_SHADER' and output.inputs[1].links[0].from_node.name=='Mix Shader'
assert all(o.parent==ctrl and o.material_slots[2].material.name==a['insert'] for o in
        [s.objects['SM_TJ_In_Visor_'+k] for k in 'CLR'])
mesh=glass.data
assert mesh.uv_layers.active.name=='UV_Base' and mesh.uv_layers.active.active_render
xf=root.matrix_world.inverted()@glass.matrix_world
pts=np.array([xf@v.co for v in mesh.vertices])
U=mesh.uv_layers[a['uv']]
actual=np.array([d.uv for d in U.data])
x0,span,height=a['uv_range']
expected=np.array([((x-x0)/span,.5+y/height)for x,y,z in pts])
err=float(abs(actual-expected[[loop.vertex_index for loop in mesh.loops]]).max())
assert err<2e-6
mask=tex.image
w,h=mask.size
assert (w,h)==(4096,512) and mask.colorspace_settings.name=='Non-Color'
digest=hashlib.sha256(mask.packed_file.data).hexdigest()
assert doc['new_data_maps'][mask.name]==digest
buf=np.empty((h,w,4),np.float32)
mask.pixels.foreach_get(buf.ravel())
assert np.isfinite(buf).all() and np.max(buf[[0,-1],:,:2])==np.max(buf[:,[0,-1],:2])==0
art=a['trace']
def runs(line):
    active=np.r_[0,(line>.5).astype(int),0]
    return [(int(u),int(v-1))for u,v in zip(np.where(np.diff(active)==1)[0],np.where(np.diff(active)==-1)[0])]
strokes={}
for x in (2.33,2.69,3.07,3.28):
    column=round((x-x0)*w/span-.5)
    rr,gg=[runs(buf[:,column,k])for k in [0,1]]
    assert len(rr)==len(gg)==2
    for ((i,j),(u,v)),sign in zip(zip(rr,gg),[-1,1]):
        assert i<u<v<j and abs((j-i+1)*height/h-art['outer'])<height/h*1.2
        assert abs(((i+j+1)/2/h-.5)*height-sign*art['radius'])<height/h
    strokes[x]=dict(outer=rr,core=gg)
centre=runs(buf[h//2,:,0])
assert len(centre)==1
turn=x0+((sum(centre[0])+1)/2/w)*span
assert abs(turn-art['turn']-art['radius'])<span/w
# Check the original mesh corners at an open pose, a partial return and shut.
checks={}
for f in (1,25,37,49,61,73,97,109,121,133,145,337,673):
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    g=glass.evaluated_get(dg)
    v=np.array([d.uv for d in g.data.uv_layers[a['uv']].data])
    assert np.array_equal(v,actual)
    checks[f]=dict(crown=[round(float(x),6) for x in root.matrix_world.inverted()@g.matrix_world@g.data.vertices[430].co],
         uv_drift=float(np.max(abs(v-actual))))
s.frame_set(1)
assert sha(file)==doc['sha256']
report=dict(sha256=doc['sha256'],test=sha(__file__),image_sha256=digest,dimensions=[w,h],samples=strokes,
         fore_turn_model_x=round(turn,6),max_uv_error=err,loops=len(actual),sampled=checks,
         note='One rounded turn, two inset strokes, no repeat on the flanks. Visible placement and finish remain estimates.')
print('CROWN',report['fore_turn_model_x'],err,digest)
with file.with_name('glass-check.json').open('x') as fh:json.dump(report,fh,indent=1);fh.write('\n')
