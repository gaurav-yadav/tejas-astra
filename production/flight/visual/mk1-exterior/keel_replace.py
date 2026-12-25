"""V65. Local wear between the nose bay and the main door strip."""
from pathlib import Path
import hashlib
import bpy
from coating import texture


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    key='TJ • V22 • Keel finish'
    material=bpy.data.materials['M_TJ_V10Quarter_V6_Airframe']
    src=bpy.data.images[key]
    slot=material.node_tree.nodes['V22 · Skin, sheen, relief and footprint']
    assert src==slot.image and src.users==1 and material.users==1
    art=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    assert src.packed_file.data==(art/'V22-keel.png').read_bytes()
    replacement=texture(key+' · margin','V65-patina.png')
    replacement.alpha_mode='CHANNEL_PACKED'
    assert tuple(replacement.size)==tuple(src.size)
    assert src.alpha_mode==replacement.alpha_mode
    assert replacement.colorspace_settings.name==src.colorspace_settings.name
    slot.image=replacement
    assert not src.users
    bpy.data.images.remove(src)
    replacement.name=key
    assert replacement.name==key
    return dict(key=key,material=material.name,digest=hashlib.sha256(replacement.packed_file.data).hexdigest())
