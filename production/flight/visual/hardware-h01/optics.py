"""Reframe the saved demo films. No new motion, typography on the aircraft
itself, simulation or mapping to a real control is implied by these graphics.
"""
import bpy
from hardware import model,prefix,scene
from surface import Finish,tidy

viewport=prefix+'Test framing'
def option():
    tree=bpy.data.node_groups.new(viewport,'ShaderNodeTree')
    tree.interface.new_socket(name='Framing',in_out='OUTPUT',socket_type='NodeSocketFloat')
    out=tree.nodes.new('NodeGroupOutput')
    v=tree.nodes.new('ShaderNodeValue')
    v.name='Framing'
    v.label='Source 0  /  Field check 1'
    v.width=234
    v.location=(-310,0)
    v.outputs[0].default_value=1.
    tree.links.new(v.outputs[0],out.inputs[0])
    return tree

def detail(f,name,option):
    def vec(op,a,b):
        n=f.node('ShaderNodeVectorMath')
        n.operation=op
        f.set(n.inputs[0],a)
        f.set(n.inputs[1],(b,b,0.) if isinstance(b,float) else b)
        return n.outputs[0]
    tree=f.tree
    original=tree.nodes['Study 02 • Film']
    uv=tree.nodes['Study 02 • Screen UV'].outputs[0]
    box=tree.nodes['Study 02 • Frame size']
    window=tree.nodes['Study 02 • Offset']
    assert window.inputs[0].links[0].from_node==box
    assert box.inputs[0].links[0].from_node.name=='Study 02 • Screen UV'
    assert original.inputs[0].links[0].from_node==window and tree.animation_data
    # Keep the original animated offset. Zero restores the old full image.
    switch=f.node('ShaderNodeGroup','Test overlay')
    switch.node_tree=option
    w=switch.outputs[0]
    sx=f.ramp(w,1.,1./{'left':.685,'centre':.742,'right':.712}[name])
    centered=vec('SUBTRACT',uv,.5)
    scaled=vec('MULTIPLY',centered,sx)
    xy=vec('ADD',scaled,.5)
    clamped=vec('MAXIMUM',vec('MINIMUM',xy,.999647),.000353)
    f.set(box.inputs[0],clamped)
    # Only sample within the active tile, including on moving test frames.
    distance=f.node('ShaderNodeSeparateXYZ')
    f.set(distance.inputs[0],scaled)
    edge=f.math('MAXIMUM',*(f.math('ABSOLUTE',s)for s in distance.outputs[:2]))
    fade=f.ramp(edge,-24.5,25.5,clamp=True)
    source=tree.nodes['Emission'].inputs['Color']
    colour=source.links[0].from_socket
    colour=f.lerp(w,colour,(.572,.827,.792),'MULTIPLY')
    field=f.lerp(f.mul(fade,w),colour,(.00129,.00574,.00584))
    primary,accent,guide=f.map('test-'+name+'.png','Face')
    field=f.lerp(f.mul(w,primary),field,(.24,.786,.327))
    field=f.lerp(f.mul(w,accent),field,(.499,.834,.813))
    field=f.lerp(f.mul(w,guide),field,(.075,.249,.148))
    # A little cover-glass variation, still dependent on the actual illumination.
    dust=f.noise(1337,2.89,.618,label='Fine optical surface')
    wipe=f.noise(62,3.442,.553,label='Hand wipe')
    smudge=f.mul(f.wear,f.ramp(wipe,-.687,1.37,clamp=True))
    f.set(source,field)
    f.set(f.bsdf.inputs['Base Color'],(.00217,.00421,.00612))
    f.set(f.bsdf.inputs['Specular IOR Level'],.296)
    f.set(f.bsdf.inputs['Specular Tint'],(.665,.839,.924))
    f.set(f.bsdf.inputs['Roughness'],f.add(.057,f.mul(.036,dust),f.mul(smudge,.079)))
    f.set(f.bsdf.inputs['Coat Weight'],.081)
    f.set(f.bsdf.inputs['Coat Roughness'],.099)
    f.set(f.bsdf.inputs['Coat Tint'],(.818,.639,.955))
    tidy(tree,f.out)

def build():
    group=option()
    for name in ('left','centre','right'):
        mat=model('In_Display_'+name).material_slots[0].material
        assert mat.name.startswith(prefix+'Zone')
        detail(Finish(existing=mat),name,group)
    scene['Optical study']='Synthetic alignment charts. Set Framing to zero for the full original film.'
