"""Adopt the two material B trials recorded in mac-visual-r01. No angular or position edits."""
import bpy

def apply():
    scene=bpy.context.scene
    result={}
    cap=bpy.data.materials['M_TJ_V01_PaintedCaps']
    for part,factor in [('MainOuterRecess',.61),('MainInset',.80)]:
        new=cap.copy()
        new.name='M_TJ_V02_'+part
        base=new.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        assert not base.is_linked
        base.default_value=(*(c*factor for c in base.default_value[:3]),1)
        new.diffuse_color=base.default_value
        for side in 'LR':
            slot=scene.objects['SM_TJ_'+part+'_'+side].material_slots[0]
            assert slot.material==cap and slot.link=='OBJECT'
            slot.material=new
        result[new.name]=dict(part=part,factor=factor,original=cap.name)
    old=bpy.data.materials['M_TJ_Study_Bakelite']
    users=sorted(o.name for o in scene.objects if any(slot.material==old for slot in o.material_slots))
    assert users==['SM_TJ_In_CentreGrip','SM_TJ_In_ThumbRest']
    new=old.copy()
    new.name='M_TJ_V02_Handhold'
    for point in new.node_tree.nodes['Color Ramp'].color_ramp.elements:
        point.color=(*(c*1.8 for c in point.color[:3]),1.)
    new.diffuse_color=(*(c*1.8 for c in old.diffuse_color[:3]),1.)
    for name in users:
        slot=next(s for s in scene.objects[name].material_slots if s.material==old)
        slot.link='OBJECT'
        slot.material=new
    result[new.name]=dict(users=users,factor=1.8,original=old.name)
    return result
