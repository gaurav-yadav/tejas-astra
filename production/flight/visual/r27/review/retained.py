"""Repeat all seven card checks after accounting for one extra static texture.
Validate geometry and confirm the new material is only on the four chosen caps.
"""
import sys
from pathlib import Path
import bpy,json,hashlib
here27=Path(__file__).resolve().parent
sys.path.insert(0,str(here27.parent))
import pass_art as art
src=here27.parents[1]/'r26/review/display.py'
assert art.sha(src.read_bytes())=='1a2a5d89de984dc8357036b60a5d0bccf8c77f9faf45f47be821d9aef84db9a5'
model=Path(bpy.data.filepath)
meta=json.loads(model.with_name('study.json').read_text())
assert art.sha(model.read_bytes())==meta['sha256'] and meta['direct_parent_sha256']==art.PARENT
parent=json.loads(Path(meta['direct_parent']).with_name('study.json').read_text())
assert meta['before']==parent['after']
assert meta['new_data_maps']=={art.IMAGE:art.DIGEST}
def packed_digest(images):
    return hashlib.sha256(json.dumps(images,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
images={i.name:art.sha(i.packed_file.data)for i in bpy.data.images if i.packed_file}
assert len(images)==46 and packed_digest(images)==meta['after']['packed']
assert images.pop(art.IMAGE)==art.DIGEST
assert len(images)==45 and packed_digest(images)==parent['after']['packed']
ob=bpy.context.scene.objects[art.NAME]
mat=bpy.data.materials[art.MATERIAL]
mesh=ob.data
assert art.positions(mesh)==meta['changes']['coordinates_faces_and_normals']
assert mat.users==1 and not mat.animation_data and not mat.node_tree.animation_data
p=mat.node_tree.nodes['Principled BSDF']
tx=p.inputs['Base Color'].links[0].from_node
assert tx.image==bpy.data.images[art.IMAGE] and tx.image.users==1
assert tx.inputs[0].links[0].from_node.uv_map==art.UV
assert not p.inputs['Emission Color'].is_linked and p.inputs['Emission Strength'].default_value==0.
uv=mesh.uv_layers[art.UV]
seen={}
for poly in mesh.polygons:
    if ob.material_slots[poly.material_index].material!=mat:continue
    assert poly.index in art.TILES and len(poly.vertices)==8
    _,x,y,w,h=art.TILES[poly.index]
    coords=[uv.data[i].uv for i in poly.loop_indices]
    xx=[v.x*768 for v in coords];yy=[(1-v.y)*384 for v in coords]
    assert max(abs(a-b)for a,b in zip((min(xx),min(yy),max(xx),max(yy)),(x,y,x+w,y+h)))<.001
    seen[poly.index]=[x,y,w,h]
assert len(seen)==4 and set(seen)==set(art.TILES)
assert art.sha((here27.parent/'marks.js').read_bytes())==meta['changes']['draw']
assert art.sha((here27.parent/'surround.png').read_bytes())==art.DIGEST
# The earlier test checks the exact 26 image set. Strip only the independently
# verified addition when running it on this descendant.
original=src.read_text()
guard="assert study['after']['packed']==read(v26/'study.json')['after']['packed']"
assert original.count(guard)==1
original=original.replace(guard,"assert packed_digest(images)==read(v26/'study.json')['after']['packed']")
original=original.replace('here=Path(__file__).parent','here=src.parent')
original=original.replace('result=dict(upper_right=', 'result=dict(previous_test=sha(src),upper_right=')
exec(compile(original,str(src),'exec'))
report=dict(source=meta['sha256'],script=sha(__file__),material=art.MATERIAL,atlas=art.DIGEST,
              mapped_rectangles=meta['changes']['paint'],other_images_unchanged=len(images),
              geometry=meta['changes']['coordinates_faces_and_normals'],emission=False,position_faces_normals_retained=True)
model.with_name('paint-check.json').write_text(json.dumps(report,indent=1)+'\n')
