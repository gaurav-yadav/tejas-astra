"""V58. Existing optional tanks. Refine the join, reflection and side strip.
All changes are confined to the existing two sets of shared materials.
"""
from pathlib import Path
import hashlib
import bpy
from coating import texture


def recoat(parts,base,after,label):
    art=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    old=bpy.data.images[label]
    assert old.packed_file.data==(art/base).read_bytes()
    slots={m for part in parts for m in part.data.materials if m and m.node_tree}
    refs=[(n,m)for m in slots for n in m.node_tree.nodes if getattr(n,'image',None)==old]
    assert len(refs)==old.users==6
    new=texture(label+' · trial',after)
    assert tuple(new.size)==tuple(old.size)==(3072,1664)
    assert old.alpha_mode==new.alpha_mode and old.colorspace_settings.name==new.colorspace_settings.name
    for n,m in refs:n.image=new
    assert old.users==0
    bpy.data.images.remove(old)
    new.name=label
    assert new.name==label and new.users==len(refs)
    return dict(map=label,file=after,hosts=sorted(m.name for n,m in refs),
                digest=hashlib.sha256(new.packed_file.data).hexdigest())


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    col=bpy.data.collections['10  |  Tank pair'].objects
    side,hull=[col['SM_TJ_'+n+'_R']for n in ('TankBlend','TankShell')]
    assert len(col)==6 and all(x.data.users==2 for x in (side,hull))
    result=recoat((hull,side),'V9-shell.png','V58-bands.png','TJ • V9 • Tank finish')
    shell,cap=hull.data.materials[:2]
    strip=side.data.materials[5]
    assert [q.name for q in (shell,cap,strip)]==[
        'M_TJ_V9Cylinder_V1_TankShell','M_TJ_V9_TankCap','M_TJ_V9Wall_V9_TankScallop']
    assert all(q.users==1 for q in (shell,cap,strip))
    # More local response in the narrow glint carried across the join.
    # Keep the broad subdued grey away from it. The red stamp stays on
    # the existing ink layer with the three downward arrows.
    n=shell.node_tree.nodes
    n['Math'].inputs[1].default_value=.775
    n['V9Cylinder · Sheen range'].inputs[1].default_value=.655
    n['V9Cylinder · Pressed detail'].inputs['Strength'].default_value=.505
    n['V9Cylinder · Pressed detail'].inputs['Distance'].default_value=.0033
    n['V9 · Signal red'].inputs[2].default_value=(.552,.045,.042,1.)
    p=n['Principled BSDF'].inputs
    p['Coat Weight'].default_value=.084
    p['Coat Roughness'].default_value=.262
    # The rounded dark nose reflects the sky in 0100. The adjacent
    # shells and this particular material are shared by the two copies.
    n=cap.node_tree.nodes
    n['Principled BSDF'].inputs['Coat Weight'].default_value=.195
    n['Principled BSDF'].inputs['Coat Roughness'].default_value=.212
    # Narrow pale interruption below the two pairs of points in 0100
    # and on the Singapore grey wall. Keep the six dark recesses legible.
    n=strip.node_tree.nodes
    n['V9Wall · Sheen range'].inputs[1].default_value=.637
    n['V9Wall · Pigment variation'].inputs[1].default_value=255./149.
    result['changed']=sorted(m.name for m in (shell,strip,cap))
    result['limits']='Daylight response, existing dot count and attitude estimates. Mesh, UVs and display pose retained.'
    return result
