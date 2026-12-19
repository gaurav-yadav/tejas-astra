"""Read-only checks on the reopened study. Validate the two printed
plates, handedness, material isolation, cloth layers and retained action
digests. None of these checks assesses the photographic likeness."""
import bpy,bmesh,hashlib,json,math,sys
from pathlib import Path
import numpy as np
src=Path(bpy.data.filepath)
sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
read=lambda path:json.loads(Path(path).read_text())
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import print_art as labels
import pass_art as art
info=read(src.with_name('study.json'))
reopened=read(src.with_name('reopen.json'))
scene=bpy.context.scene
assert bpy.app.background and info['revision']=='mac-visual-r31'
assert info['sha256']==sha(src)==reopened['sha256']
assert info['direct_parent_sha256']==sha(info['direct_parent'])==art.PARENT
assert info['before']==read(Path(info['direct_parent']).with_name('study.json'))['after']
assert reopened['verified']==info['after']
for slot in ('objects','timeline','eyes','curves','actions','lighting'):
    assert info['before'][slot]==info['after'][slot]
for f,digest in info['scripts'].items():
    assert sha(f)==digest
def surface(mat):
    assert not mat.animation_data and not mat.node_tree.animation_data
    p=mat.node_tree.nodes['Principled BSDF']
    assert not p.inputs['Emission Color'].is_linked
    assert not p.inputs['Emission Strength'].is_linked and p.inputs['Emission Strength'].default_value==0
    return p
mat=bpy.data.materials[labels.MAT]
tex=surface(mat).inputs['Base Color'].links[0].from_node
image=bpy.data.images[labels.NAME]
assert tex.image==image and image.users==1 and mat.users==2
assert image.source=='FILE' and image.packed_file and list(image.size)==[512,704]
assert image.colorspace_settings.name=='Non-Color'
assert tex.inputs[0].links[0].from_node.uv_map==labels.UV
h=hashlib.sha256(image.packed_file.data).hexdigest()
assert info['new_data_maps']=={image.name:h} and info['changes']['print_sha']==h
sides={}
cloth={}
for i,key in enumerate(art.CHEEKS):
    obj=scene.objects[key];me=obj.data
    assert len(me.vertices)==262 and len(me.polygons)==157
    bm=bmesh.new();bm.from_mesh(me)
    assert all(e.is_manifold for e in bm.edges) and all(p.calc_area()>0 for p in bm.faces)
    bm.free()
    face,=[p for p in me.polygons if obj.material_slots[p.material_index].material==mat]
    assert len(face.vertices)==8 and face.index==info['changes']['cheek'][key]['face']
    pose=scene.objects['TJ • Root'].matrix_world.inverted()@obj.matrix_world
    points=np.asarray([tuple(pose@me.vertices[j].co)for j in face.vertices])
    uvs=np.asarray([tuple(me.uv_layers[labels.UV].data[j].uv)for j in face.loop_indices])
    assert np.allclose(uvs.min(axis=0),[i/2,0]) and np.allclose(uvs.max(axis=0),[i/2+.5,1.])
    # Increasing u must head towards the viewer's right, increasing v up.
    basis=np.column_stack((uvs[:,0],uvs[:,1],np.ones(len(uvs))))
    dx,dy,offset=np.linalg.lstsq(basis,points,rcond=None)[0]
    fitted=basis@np.vstack((dx,dy,offset))
    residual=float(np.abs(fitted-points).max())
    assert residual<1.e-6 and dy[2]>0 and (1-2*i)*dx[0]<0
    assert (1-2*i)*np.cross(dx,dy)[1]>0
    assert np.allclose([np.linalg.norm(dx)/2,np.linalg.norm(dy)],[.029,.082],atol=2.e-6)
    sides[key]=dict(plate=face.index,uv_bounds=[uvs.min(axis=0).tolist(),uvs.max(axis=0).tolist()],
        right=dx.tolist(),up=dy.tolist(),fit_error=residual,verts=len(me.vertices),
        faces=len(me.polygons),manifold_edges=True)
for key,(short,hue,spacing)in art.CLOTH.items():
    obj=scene.objects[key];m=obj.material_slots[0].material
    assert m.users==1 and m.name=='M_TJ_V31_'+short
    assert np.allclose(m.diffuse_color[:3],art.pigment(hue))
    surface(m)
    uv=[n.uv_map for n in m.node_tree.nodes if n.type=='UVMAP']
    assert 'UV_V05_Fabric'in uv and 'UV_V05_Crease'in uv
    assert all(obj.data.uv_layers.get(name)is not None for name in uv)
    charts=[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.packed_file]
    assert charts and labels.NAME not in charts
    cloth[key]=dict(material=m.name,colour=hue,packed=charts,uv=uv,scale_in_build=spacing)
record=dict(source=sha(src),parent=art.PARENT,check=sha(__file__),texture=h,
            sides=sides,cloth=cloth,animated_materials=False,emission=False,
            limits='Static checks on four seat pieces only. Rig, display and contact tests have separate records.')
src.with_name('seat-check.json').write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
print('Verified both printed plates and two textile materials',h)
