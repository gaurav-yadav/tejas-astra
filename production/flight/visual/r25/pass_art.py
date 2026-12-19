"""Compare the small collar and adjoining narrow band with the earlier
finish. Isolate both material slots so that the connected petals, paint,
lights and all keyframes stay intact. Colour choices are illustrative.
"""
import bpy
PARENT='f299a0b62205e8c4b9cbaf6433e78c13a3f7e243ac0d458eceb56e66bab6ac6a'
SCOPE='Two local satin metal finishes at the tail. Keep the collar, petal, fuselage and brake geometry and the visual animation.'
TINT={'Collar':('ShoulderBand','565c61',.66,.44,.61),
      'CollarEdge':('V03_RearBand','aaada9',.645,.355,.535)}
def linear(q):
    u=int(q,16)/255
    return u/12.92 if u<=.04045 else ((u+.055)/1.055)**2.4
def state(m):
    nodes=m.node_tree.nodes
    rough=nodes['Map Range']
    shader=nodes['Principled BSDF']
    return dict(name=m.name,tint=list(nodes['Color'].outputs[0].default_value),
        metal=shader.inputs['Metallic'].default_value,range=[rough.inputs[k].default_value for k in ('To Min','To Max')],
        viewport=list(m.diffuse_color),viewmetal=m.metallic,viewrough=m.roughness)
def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r24'
    details={}
    for key,(source,hex_value,metal,lo,hi)in TINT.items():
        name='SM_TJ_'+key
        ob=s.objects[name]
        m0=ob.active_material
        assert len(ob.material_slots)==1 and ob.data.users==1 and not ob.animation_data
        assert m0==bpy.data.materials['M_TJ_'+source]and any(v.material==m0 for v in s.objects['SM_TJ_Rim'].material_slots)
        initial=state(m0)
        m=m0.copy()
        m.name='M_TJ_V25_'+key
        color=[linear(hex_value[i:i+2])for i in (0,2,4)]+[1.]
        m.diffuse_color=color
        m.metallic=metal
        m.roughness=(lo+hi)*.5
        nodes=m.node_tree.nodes
        shader=nodes['Principled BSDF']
        assert nodes['Mix (Legacy)'].inputs[1].links[0].from_node==nodes['Color']
        assert shader.inputs['Roughness'].links[0].from_node==nodes['Map Range']
        nodes['Color'].outputs[0].default_value=color
        shader.inputs['Metallic'].default_value=metal
        for k,val in zip(('To Min','To Max'),(lo,hi)):nodes['Map Range'].inputs[k].default_value=val
        ob.material_slots[0].material=m
        assert ob.active_material==m and any(v.material==m0 for v in s.objects['SM_TJ_Rim'].material_slots)
        assert m.users==1 and state(m0)==initial
        details[name]=dict(previous=initial,selected=state(m),artist_swatch=hex_value)
    return details
def validate(a,b):
    report={}
    for k,v in a.items():
        if k!='slots':assert v==b[k],k
        if not isinstance(v,dict):continue
        assert v.keys()==b[k].keys()
        changed=sorted(n for n in v if v[n]!=b[k][n])
        assert changed==(['SM_TJ_Collar','SM_TJ_CollarEdge']if k=='slots'else []),(k,changed)
        report[k]=dict(new=[],removed=[],changed=changed)
    return report
