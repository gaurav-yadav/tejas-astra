"""V59 · lower wing skins. Keep the V8 upper colour and identifiers."""
import bpy
import hashlib
from pathlib import Path
from coating import texture
from cutline import get


def replace(key,original,new_file,hosts):
    art=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    names=sorted({get(x).material_slots[0].material.name for x in hosts})
    old=bpy.data.images[key]
    assert old.users==len(names)
    assert old.packed_file.data==(art/original).read_bytes()
    image=texture(key+' · pending',new_file)
    assert tuple(old.size)==tuple(image.size) and old.alpha_mode==image.alpha_mode
    assert old.colorspace_settings.name==image.colorspace_settings.name
    for m in names:
        node,=[n for n in bpy.data.materials[m].node_tree.nodes if getattr(n,'image',None)==old]
        node.image=image
    assert not old.users
    bpy.data.images.remove(old)
    image.name=key
    assert image.name==key and image.users==len(names)
    return dict(image=key,source=original,filename=new_file,hosts=names,
                digest=hashlib.sha256(image.packed_file.data).hexdigest())


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    trailing=replace('TJ • V8 • Rear wing finish','V8-rear-wing.png','V59-trailing.png',
       [z+'_'+sd for z in ('OuterEdge','InnerEdge','V8_CoverOuter','V8_CoverInner') for sd in 'LR'])
    fixed=replace('TJ • V17 • Lower wash','V17-lower-wash.png','V59-fixed.png',['Wing_L','Wing_R'])
    return dict(trailing=trailing,fixed=fixed,
                limits='Original underside reflection variation. Both sides share each revised map.')
