"""Rebalance the existing glass and card branches of the three visual test faces.
No drawing, input channel, geometric screen or driver is added.
"""
import bpy
CHOICES={
    'old':(.145,.195,2.05,.5,(.003,.008,.009)),
    'mid':(.43,.153,2.83,.49,(.003,.010,.015)),
    'gloss':(.69,.110,5.05,.52,(.003,.009,.014)),
    'soft':(.48,.245,3.16,.62,(.004,.012,.017))}
def apply(mode):
    result={}
    w,r,power,level,base=CHOICES[mode]
    for key in ['left','centre','right']:
        obj=bpy.context.scene.objects['SM_TJ_In_Display_'+key]
        mat=obj.material_slots[0].material
        assert mat.name=='M_TJ_Study_Display_'+key and mat.users==1
        tree=mat.node_tree
        nodes=tree.nodes
        card=nodes['Study 02 • Film']
        em,bs,mix=nodes['Emission'],nodes['Principled BSDF'],nodes['V06 · Glass share']
        assert em.inputs[0].links[0].from_node==card
        assert card.image.packed_file and tree.animation_data.action
        assert mix.inputs[1].links[0].from_node==em and mix.inputs[2].links[0].from_node==bs
        assert nodes['Material Output'].inputs[0].links[0].from_node==mix
        assert not mix.inputs[0].is_linked and not em.inputs[1].is_linked
        assert abs(mix.inputs[0].default_value-.145)<1e-6 and abs(em.inputs[1].default_value-2.05)<1e-6
        if mode!='old':
            mix.inputs[0].default_value=w
            mix.label='Glass and test card'
            em.inputs[1].default_value=power
            bs.inputs['Roughness'].default_value=r
            bs.inputs['Specular IOR Level'].default_value=level
            bs.inputs['Base Color'].default_value=(*base,1)
            mat.name='M_TJ_V21_Display_'+key
        result[key]=dict(mesh=obj.name,material=mat.name,source=card.image.name,weight=w,
            roughness=r,power=power,specular=level,base=base,card_factor=round(power*(1-w),6))
    return result
