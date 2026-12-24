"""Fine object-space paint variation for original close-view materials.

The shader changes surface colour and specular breakup only. Its coordinates
follow the object. It contains no livery text or photo samples.
"""
import bpy


def grain(mat,amount=.20,gloss=.09,scale=84,relief=.00012):
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    # Add to simple new finishes only. Never replace a texture input.
    assert not shader.inputs["Base Color"].is_linked and not shader.inputs["Roughness"].is_linked
    def node(kind,xy,lab):
        n=nodes.new('ShaderNode'+kind)
        n.location=xy
        n.label=lab
        return n
    coords=node('TexCoord',(-1260,120),'Local coordinates')
    noise=node('TexNoise',(-1040,130),'Paint scatter')
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=3.4
    noise.inputs['Roughness'].default_value=.68
    links.new(coords.outputs['Object'],noise.inputs['Vector'])
    for key,delta,y in (('Base Color',amount,332),('Roughness',gloss,38)):
        socket=shader.inputs[key]
        ramp=node('ValToRGB',(-770,y),key+' variation')
        links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
        for e,f in zip(ramp.color_ramp.elements,[-1,1],strict=True):
            e.position=.5+.235*f
            if key=='Base Color':
                col=socket.default_value[:3]
                e.color=(*[min(1,c*(1+delta*f))for c in col],1)
            else:
                e.color=(*(3*[max(.1,min(.85,socket.default_value-delta*f))]),1)
        links.new(ramp.outputs[0],socket)
    if relief:
        assert not shader.inputs['Normal'].is_linked
        bump=node('Bump',(-543,-241),'Fine paint grain')
        bump.inputs['Strength'].default_value=.28
        bump.inputs['Distance'].default_value=relief
        links.new(noise.outputs['Fac'],bump.inputs['Height'])
        links.new(bump.outputs[0],shader.inputs['Normal'])
