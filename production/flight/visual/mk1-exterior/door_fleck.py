"""V63. The short marks sit on the existing plate. Leave the 97 selectable."""
from pathlib import Path
import hashlib
import bpy
from coating import texture


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    key='TJ • V21 • Door finish'
    material=bpy.data.materials['M_TJ_V2Lower_DoorDigits']
    src=bpy.data.images[key]
    slot=material.node_tree.nodes['V21 · Edge and paint']
    assert src==slot.image and src.users==1 and material.users==2
    art=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    assert src.packed_file.data==(art/'V21-main-face.png').read_bytes()
    replacement=texture(key+' · margin','V63-rim.png')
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
