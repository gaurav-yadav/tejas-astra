"""V66. The local lower sweep of the pale nose and the three warm touches."""
from pathlib import Path
import hashlib
import bpy
from coating import texture


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    key='TJ • V25 • Cone finish'
    material=bpy.data.materials['M_TJ_V25_PaleNose']
    src=bpy.data.images[key]
    slot=material.node_tree.nodes['V25 · Wash, sheen, line and disc']
    assert src==slot.image and src.users==1 and material.users==1
    art=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    assert src.packed_file.data==(art/'V25-cone.png').read_bytes()
    replacement=texture(key+' · margin','V66-chalk.png')
    replacement.alpha_mode='CHANNEL_PACKED'
    assert tuple(replacement.size)==tuple(src.size)
    assert src.alpha_mode==replacement.alpha_mode
    assert replacement.colorspace_settings.name==src.colorspace_settings.name
    slot.image=replacement
    assert not src.users
    bpy.data.images.remove(src)
    replacement.name=key
    assert replacement.name==key
    # V13 set the size of these three caps. Keep the highlights in the
    # existing faces. Preserve the separate dark blade and pale squares.
    trim=bpy.data.objects['SM_TJ_V2_KeelTrim'].data
    warm=trim.materials[3]
    assert warm.name=='M_TJ_V2_KeelOchre' and warm.users==1
    assert sum(p.material_index==3 for p in trim.polygons)==48
    bs=warm.node_tree.nodes['Principled BSDF'].inputs
    assert abs(bs['Roughness'].default_value-.473)<1.e-5
    bs['Base Color'].default_value=warm.diffuse_color=(.768,.413,.093,1.)
    bs['Roughness'].default_value=warm.roughness=.407
    bs['Metallic'].default_value=warm.metallic=.157
    return dict(key=key,material=material.name,warm=warm.name,
                digest=hashlib.sha256(replacement.packed_file.data).hexdigest())
