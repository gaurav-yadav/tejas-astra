"""V34 · Original lining finish and the dim ring visible in the rear opening.
Apply to the V33 UV strips. The ring is paint on the existing dark end face.
"""
import bpy
from cutline import get
from coating import texture

def place(material,prefix):
    tree=material.node_tree
    bs=tree.nodes['Principled BSDF']
    lo=min(n.location.y for n in tree.nodes)-450
    def put(typ,label,x,y,values=None):
        n=tree.nodes.new('ShaderNode'+typ)
        n.name=n.label='V34 · '+prefix+' '+label
        n.location=bs.location.x+x*228,lo+y*245
        n.width=178
        for i,q in (values or {}).items():
            if hasattr(q,'is_output'):
                tree.links.new(q,n.inputs[i])
            else:
                n.inputs[i].default_value=q
        return n
    return bs,put,tree.links.new


def finish(material,image,outer=False):
    assert material.users==1
    bs,put,link=place(material,'Edge' if outer else 'Liner')
    uv=put('UVMap','strips',-8,0)
    uv.uv_map='UV_H01' if outer else 'UV_Base'
    read=put('TexImage','marks and stain',-7,0,{0:uv.outputs[0]})
    read.image=image
    read.extension='EXTEND'
    read.interpolation='Linear'
    channels=put('SeparateColor','data',-6,0,{0:read.outputs['Color']})
    def overlay(tag,x,y,key,inp,v,w=1.):
        target=bs.inputs[inp]
        a=target.links[0].from_socket if target.is_linked else target.default_value[:]
        n=put('MixRGB',tag,x,y,{0:w,1:a,2:v})
        n.blend_type=key
        link(n.outputs[0],target)
    def math(tag,x,y,mode,a,b):
        n=put('Math',tag,x,y,{0:a,1:b})
        n.operation=mode
        return n
    # The tint is deliberately small. Most of the warm contrast in the
    # apron sequence comes from light reaching the near inner wall.
    k=math('value',-5,0,'MULTIPLY',channels.outputs[0],255./168.)
    if outer:
        overlay('pressed edge marks',-2,0,'MULTIPLY','Base Color',k.outputs[0],.964)
    else:
        base=put('MixRGB','warm wash',-4,0,{0:1.,1:k.outputs[0],2:(1.374,1.10,.838,1.)})
        base.blend_type='MULTIPLY'
        overlay('flecks and paired dots',-2,0,'MULTIPLY','Base Color',base.outputs[0],.975)
    offset=math('scuffs',-5,-1,'SUBTRACT',channels.outputs[1],128./255.)
    target=bs.inputs['Roughness']
    prior=target.links[0].from_socket if target.is_linked else target.default_value
    sheen=math('roughness',-3,-1,'ADD',prior,offset.outputs[0])
    sheen.use_clamp=True
    link(sheen.outputs[0],target)
    target=bs.inputs['Normal']
    bump=put('Bump','marks',-3,-2,{'Strength':.422,'Distance':.0041,'Height':channels.outputs[2]})
    if target.is_linked:link(target.links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],target)


def shade():
    # f06824 and f06836 show a faint ring against a nearly black centre.
    # It stays on the existing recessed cap and reacts to external light.
    obj=get('Back')
    material=obj.material_slots[0].material
    assert material.users==1 and material.name=='M_TJ_EndShadow'
    bs,put,link=place(material,'End')
    assert not bs.inputs['Base Color'].is_linked
    coords=put('TexCoord','existing disc',-7,0)
    split=put('SeparateXYZ','local axes',-6,0,{0:coords.outputs['Generated']})
    cross=put('CombineXYZ','aft field',-5,0,{0:split.outputs['Y'],1:split.outputs['Z']})
    dist=put('VectorMath','radius',-4,0,{0:cross.outputs[0],1:(.5,.5,0.)})
    dist.operation='DISTANCE'
    ramp=put('ValToRGB','diffuse ring',-2,0,{0:dist.outputs['Value']})
    band=ramp.color_ramp
    band.interpolation='EASE'
    band.elements[0].color=(.011,.010,.009,1.)
    band.elements[1].color=(.009,.009,.009,1.)
    for r,tone in ((.151,(.008,.008,.008)),(.196,(.007,.007,.008)),
                   (.211,(.023,.019,.016)),(.225,(.033,.027,.023)),
                   (.233,(.018,.016,.015)),(.249,(.007,.007,.007)),
                   (.312,(.0065,.0065,.0065)),(.373,(.012,.012,.012)),
                   (.427,(.009,.009,.009))):
        d=band.elements.new(r)
        d.color=(*tone,1.)
    link(ramp.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.863
    bs.inputs['Specular IOR Level'].default_value=.092
    return material.name


def apply():
    obj=get('RimFoldedLining')
    assert bpy.app.background and len(obj.data.polygons)==1296
    assert obj.data.uv_layers.active.name=='UV_Base'
    image=texture('TJ • V34 • Inner finish','V34-inner.png')
    assert tuple(image.size)==(1536,4608)
    mats=[]
    for slot in obj.material_slots:
        finish(slot.material,image)
        mats.append(slot.material.name)
    from petals import SHEET
    metal=bpy.data.objects[SHEET].material_slots[2].material
    assert metal.name=='H01 • Sheet  /  warm alloy'
    edge=texture('TJ • V34 • Sheet edges','V34-edge.png')
    assert tuple(edge.size)==(1536,5120)
    finish(metal,edge,outer=True)
    return dict(image=image.name,materials=mats,centre=shade(),channel='UV_Base',
                edge=edge.name,metal=metal.name,outer_uv='UV_H01')
