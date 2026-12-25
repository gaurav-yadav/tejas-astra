"""V75. Follow both intake lips with a smoother receding tone.

The field shots grazed the pale side of the V24 gradient for too long.
Use the actual front row of each existing return to place the fade. The
two sides have opposite vertex order. No change to the outer rolled lip.
"""
import bpy
from coating import attribute
from cutline import get


def mapping(ob):
    mesh=ob.data
    assert len(mesh.vertices)==120 and len(mesh.polygons)==80
    assert mesh.users==1
    offsets=[]
    for j in range(40):
        v=mesh.vertices
        d=v[j].co.x-v[40+j].co.x
        assert .590<d<.594
        offsets.append(d)
    def project(p,points):
        coords=[]
        for i in p.vertices:
            # First 40 points are shared with the lip. The next 40
            # lead into the existing dark centre of the opening.
            x=(0.,1.,1.2)[i//40]
            z=mesh.vertices[i%40].co.z
            coords.append((x,z-1.))
        return coords
    attribute(ob,'UV_V75_Return',project)
    return dict(rim=40,range=[min(offsets),max(offsets)])


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    pair=[get('Mouth_'+s) for s in 'LR']
    m=pair[0].data.materials[0]
    assert m.name=='M_TJ_Opening' and m.users==2
    assert all(o.data.materials[0]==m and o.data.materials[1].name=='M_TJ_Depth' for o in pair)
    result={o.name:mapping(o) for o in pair}
    nt=m.node_tree
    nodes=nt.nodes
    link=nt.links.new
    bs=nodes['Principled BSDF']
    mix,=[n for n in nodes if n.label=='V24 · Pale to deep grey']
    fade,=[n for n in nodes if n.label=='V24 · Outer rolled edge']
    axis=fade.inputs[0].links[0].from_node
    old=axis.inputs[0].links[0].from_node
    assert old.type=='TEX_COORD' and fade.interpolation_type=='SMOOTHERSTEP'
    uv=nodes.new('ShaderNodeUVMap')
    uv.uv_map='UV_V75_Return'
    uv.location=old.location
    uv.label='V75 · Inside each lip'
    link(uv.outputs[0],axis.inputs[0])
    nodes.remove(old)
    # The lower return stays softly lit. Retain a little light even
    # at oblique angles, but lose the earlier silver field in full sun.
    fade.label='V75 · Inner wall'
    fade.inputs[1].default_value=.034
    fade.inputs[2].default_value=.748
    # A short, stronger change on entry. Keep a long second fade
    # for the gentle curve visible in the front quarter views.
    turn=nodes.new('ShaderNodeMapRange')
    turn.location=(fade.location.x,fade.location.y-342)
    turn.interpolation_type='SMOOTHSTEP'
    turn.label='V75 · Turn behind the lip'
    turn.inputs[1].default_value=-.019
    turn.inputs[2].default_value=.251
    link(axis.outputs['X'],turn.inputs[0])
    drop=nodes.new('ShaderNodeMixRGB')
    drop.location=(mix.location.x,mix.location.y-317)
    drop.label='V75 · Grey at the turn'
    drop.inputs[1].default_value=(.187,.224,.246,1.)
    drop.inputs[2].default_value=(.067,.083,.099,1.)
    link(turn.outputs[0],drop.inputs[0])
    link(drop.outputs[0],mix.inputs[1])
    mix.label='V75 · Grey to slate'
    mix.inputs[2].default_value=(.021,.029,.038,1.)
    bs.inputs['Roughness'].default_value=.547
    return dict(sides=result,material=m.name,uv=uv.uv_map)
