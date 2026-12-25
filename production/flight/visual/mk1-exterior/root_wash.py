"""V73. Isolate the upper wing-root finish from all other wing markings."""
from pathlib import Path
import hashlib
import bpy
from coating import texture
from cutline import get


def replace(mat,label,source,filename):
    key='TJ • V15 • '+label
    art=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    old=bpy.data.images[key]
    assert old.users==1 and old.packed_file.data==(art/source).read_bytes()
    nodes=[n for n in mat.node_tree.nodes if getattr(n,'image',None)==old]
    assert len(nodes)==1
    new=texture(key+' · pending',filename)
    assert tuple(old.size)==tuple(new.size) and old.alpha_mode==new.alpha_mode
    assert old.colorspace_settings.name==new.colorspace_settings.name
    nodes[0].image=new
    assert not old.users
    bpy.data.images.remove(old)
    new.name=key
    assert new.users==1 and new.name==key
    return dict(digest=hashlib.sha256(new.packed_file.data).hexdigest(),
                key=key,source=source,file=filename)


def fasteners():
    from coating import attribute,layer
    from math import tau,cos,sin
    name='M_TJ_V1_SkinFastener'
    old=bpy.data.materials[name]
    assert old.users==2
    image=texture('TJ • V73 • Wing points','V73-pins.png')
    uv='UV_V73Detail'
    new=layer(old,'V73',uv,image,contrast=.98,rough=.68,relief=.00068,strength=.634)
    for side in 'LR':
        item=get('V1_SkinWing_'+side)
        assert item.data.materials[0]==old
        assert len(item.data.polygons)==33
        def row(p,points):
            if p.material_index:return [(.9375,.0625)]*len(points)
            assert len(points)==8 and p.index<31
            j,i=divmod(p.index+(0 if side=='L' else 32),8)
            return [((i+.5+.39*cos(k*tau/8))/8,1.-(j+.5+.39*sin(k*tau/8))/8)
                    for k in range(8)]
        attribute(item,uv,row)
        item.data.materials[0]=new
    assert old.users==0 and new.users==2
    bpy.data.materials.remove(old)
    new.name=name
    assert new.name==name
    return dict(material=name,image=image.name,uv=uv,
                digest=hashlib.sha256(image.packed_file.data).hexdigest())


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    mat=bpy.data.materials['M_TJ_V1_SkinWingPrint']
    assert mat.users==2
    assert all(get('Wing_'+s).material_slots[0].material==mat for s in 'LR')
    return dict(material=mat.name,pins=fasteners(),maps=[
        replace(mat,'Wing covers','V15-wing-detail.png','V73-dabs.png'),
        replace(mat,'Wing markings','V15-wing-register.png','V73-fade.png'),
        replace(mat,'Wing wash','V15-wing-colour.png','V73-wash.png')])
