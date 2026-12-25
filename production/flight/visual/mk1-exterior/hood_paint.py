"""V68. Bind two revised original shoulder maps on the fixed fuselage."""
import hashlib
from pathlib import Path
import bpy
from coating import texture
from cutline import get


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    mat=get('Body').data.materials[0]
    assert mat.users==1 and mat.name=='M_TJ_V10Quarter_V6_Airframe'
    root=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    changes={}
    for name,old,new in (
        ('TJ • V6 • Shoulder marks','V6-shoulder.png','V68-numbers.png'),
        ('TJ • V10 • Brake surround','V56-tabs.png','V68-step.png')):
        src=bpy.data.images[name]
        assert src.users==1 and src.packed_file.data==(root/old).read_bytes()
        slot,=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==src]
        revised=texture(name+' · 68',new)
        assert revised.alpha_mode==src.alpha_mode
        assert revised.colorspace_settings.name==src.colorspace_settings.name
        assert tuple(revised.size)==tuple(src.size)
        slot.image=revised
        assert not src.users
        bpy.data.images.remove(src)
        revised.name=name
        assert revised.name==name
        changes[name]=hashlib.sha256(revised.packed_file.data).hexdigest()
    return changes
