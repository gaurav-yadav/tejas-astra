"""Daylight study. Preserve original illumination and geometry."""
import bpy
from hardware import prefix
from surface import Finish, tidy
from finishes import incoming

controls='C06 • Ambient finish'
pigments={
    'Wine':(.031,.030,.038),
    'Slate':(.123,.135,.121),
    'Smoke green':(.038,.054,.043),
    'Slate blue':(.026,.043,.064),
}

def create():
    assert controls not in bpy.data.node_groups
    g=bpy.data.node_groups.new(controls,'ShaderNodeTree')
    g.interface.new_socket(name='Day',in_out='OUTPUT',socket_type='NodeSocketFloat')
    out=g.nodes.new('NodeGroupOutput')
    knob=g.nodes.new('ShaderNodeValue')
    knob.location=(-240,0)
    knob.name='Day'
    knob.label='Night 0  /  Day 1'
    knob.outputs[0].default_value=1.
    g.links.new(knob.outputs[0],out.inputs['Day'])

def daylight(on):
    bpy.data.node_groups[controls].nodes['Day'].outputs[0].default_value=float(on)

def mix(f):
    n=f.node('ShaderNodeGroup','Ambient finish')
    n.node_tree=bpy.data.node_groups[controls]
    return n.outputs['Day']

def key(label,target):
    f=Finish(existing=bpy.data.materials[prefix+'Window key  /  '+label])
    b=f.bsdf.inputs
    day=mix(f)
    insert,=[n for n in f.tree.nodes if n.label=='Light-transmitting insert']
    body=insert.inputs[1]
    old=incoming(body)
    # Keep the original shoulder transmission, polished spots and touch mask.
    haze=f.noise(370,3,.62,label='Resin cloud')
    dye=f.lerp(1.,target,f.ramp(haze,.84,1.16),'MULTIPLY')
    tint=f.lerp(.23,dye,old)
    shoulder=f.node('ShaderNodeAttribute','Mould return')
    shoulder.attribute_name='Opal'
    tint=f.lerp(f.mul(shoulder.outputs['Fac'],.46),tint,old)
    f.set(body,f.lerp(day,old,tint))
    # Daylight softens the green cast of the translucent lettering.
    legend=insert.inputs[2]
    f.set(legend,f.lerp(f.mul(day,.58),incoming(legend),(.76,.786,.725)))
    rough=incoming(b['Roughness'])
    f.set(b['Roughness'],f.add(rough,f.mul(day,.02)))
    coat=b['Coat Weight']
    f.set(coat,f.ramp(day,incoming(coat),.036))
    tidy(f.tree,f.out)

def apply():
    create()
    for label,colour in pigments.items():
        key(label,colour)
    for name,colour,strength in [
            ('Dark square insert',(.068,.07,.071),.56),
            ('Grey key edging',(.36,.372,.38),.56),
            ('Milk-grey insert',(.31,.338,.318),.46)]:
        f=Finish(existing=bpy.data.materials[prefix+name])
        b=f.bsdf.inputs['Base Color']
        patina=f.noise(680,2.5,.56,label='Satin edge')
        tint=f.lerp(1.,colour,f.ramp(patina,.87,1.13),'MULTIPLY')
        f.set(b,f.lerp(f.mul(mix(f),strength),incoming(b),tint))
        tidy(f.tree,f.out)
