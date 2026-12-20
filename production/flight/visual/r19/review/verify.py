"""Reopen the real active materials. Repeat the dedicated UV and attachment
check from 18 first, with this file's own mask and channel widths.
"""
from pathlib import Path
import hashlib
prev=Path('production/flight/visual/r18/review/attachment.py')
assert hashlib.sha256(prev.read_bytes()).hexdigest()=='1bf00688dd8ed6641524ff91b76a2f7f5c8462225cfd1ac2730667f0127063ff'
exec(compile(prev.read_text(),str(prev),'exec'))
optic=a['optic']
piece=s.objects['SM_TJ_CabinGlassEdge']
m=piece.material_slots[0].material
assert m.name==optic['name'] and m.users==1
assert len(piece.data.vertices)==6 and len(piece.data.polygons)==1
assert piece.data.uv_layers.active.name=='UV_Base' and piece.data.uv_layers.active.active_render
assert not m.animation_data and not m.node_tree.animation_data
tree=m.node_tree
pick=lambda label:next(n for n in tree.nodes if n.label==label)
image=pick('Narrow edge').image
assert image.name==optic['pack'] and image.packed_file
assert image.colorspace_settings.name=='Non-Color'
assert doc['new_data_maps'][image.name]==hashlib.sha256(image.packed_file.data).hexdigest()
assert pick('Narrow edge').inputs[0].links[0].from_node.uv_map==optic['uv']
assert not any(n.type in ('EMISSION','SCRIPT') for n in tree.nodes)
assert set(n.image.name for n in tree.nodes if n.type=='TEX_IMAGE')=={image.name}
transmit=pick('Green-grey to violet')
colours=np.array([transmit.inputs[i].default_value for i in [1,2]])
assert abs(colours-np.array(optic['transmit'])).max()<1e-6
assert pick('Transmission').inputs[0].links[0].from_node==transmit
assert all(v in [0,1] or 0<v<1 for v in colours.ravel())
uv=piece.data.uv_layers[optic['uv']]
x,y=image.size
buffer=np.empty((y,x,4),np.float32)
image.pixels.foreach_get(buffer.ravel())
assert buffer[y//2,x//2,0]==0 and np.isfinite(buffer).all()
edges={}
for t in (.23,.5,.77):
    ix=round((x-1)*t)
    row=runs(buffer[ix,:,0]);col=runs(buffer[:,ix,0])
    assert len(row)==len(col)==2,(t,row,col)
    edges[t]=dict(across=row,up=col)
assert all(max(z.uv)<1 and min(z.uv)>0 for z in uv.data)
assert sha(file)==doc['sha256'] and not bpy.utils.blend_paths(absolute=True,packed=False,local=True)
scope={k:(doc['before'][k]==doc['after'][k]) for k in ('lighting','eyes','objects','shapes','curves','actions','timeline')}
assert all(scope.values())
with file.with_name('optic-check.json').open('x') as fp:
    json.dump(dict(sha256=sha(file),script=sha(__file__),original=sha(prev),surface=piece.name,faces=1,
       vertices=6,coverage_samples=edges,transmit=colours.round(5).tolist(),unchanged=scope,
       mask=doc['new_data_maps'],note='A single clear sheet, no added projection or drawing surface. Tests on the saved Blender materials only.'),fp,indent=1)
    fp.write('\n')
print('Optic',scope,edges)
