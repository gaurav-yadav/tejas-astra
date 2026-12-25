"""V48 · Tyre wear for the two small nose wheels.
Both copy the same two materials from the main gear. Only these copies
use the new tyre layers and the less saturated inherited dot pattern.
"""
from math import atan2, tau, remainder

from coating import layer, texture, attribute
from cutline import get

UV='UV_V48_Casing'
PAINTS=['M_TJ_Tyre','M_TJ_ContactBand']


def project(o,side):
    # The 19 existing loops wrap from one bead across the tread and
    # return to the other. U increases with angle on both sides.
    m=o.data
    assert len(m.vertices)==64*19 and len(m.polygons)==64*19
    xf=o.parent.matrix_world.inverted()@o.matrix_world
    p=[xf@v.co for v in m.vertices]
    for j,pt in enumerate(p):
        assert abs(remainder(atan2(pt.z,pt.x)-(j%64)*tau/64,tau))<.00001
    distance=[0.]
    for i in range(64,len(p),64):
        distance.append(distance[-1]+(p[i]-p[i-64]).length)
    assert abs(distance[-1]-.301975)<.00001
    def unwrap(poly,points):
        rows={i//64 for i in poly.vertices}
        seam=any(i%64==63 for i in poly.vertices)
        assert len(rows)==2
        for i in poly.vertices:
            u=(i%64)/64.
            if not u and seam:u=1.
            v=distance[i//64]/distance[-1]
            if side=='L':v=1.-v
            # Hidden cylindrical closure uses a neutral strip at the bead.
            if rows=={0,18}:v=.003 if i//64==0 else .008
            yield u,.5*v+(.5 if side=='R' else 0.)
    return unwrap


def copy(src,im):
    mat=layer(src,'V48',UV,im,contrast=1.,rough=1.,relief=.0025,strength=.47)
    tree=mat.node_tree
    nodes=tree.nodes
    nodes['V48 · Pigment variation'].inputs[1].default_value=255./128.
    im_node=nodes['V48 · Finish · colour, roughness, relief']
    im_node.extension='REPEAT'
    coat=nodes['Color'].outputs[0]
    if src.name==PAINTS[1]:
        coat.default_value=(.032,.035,.041,1.)
    if src.name==PAINTS[0]:
        coat.default_value=(.023,.026,.032,1.)
        old=next(n for n in nodes if n.label=='Paint • Wheels')
        prev=old.inputs[0].links[0].from_socket
        assert prev.name=='Alpha' and prev.node.image.name=='TJ • Wheels • LA-5097'
        level=nodes.new('ShaderNodeMath')
        level.operation='MULTIPLY'
        level.label='Subdued tyre flecks'
        level.location=old.location.x-195,old.location.y+138
        level.inputs[1].default_value=.123
        tree.links.new(prev,level.inputs[0])
        tree.links.new(level.outputs[0],old.inputs[0])
        # Retain the earlier variation under an interrupted pale rub.
        # The data alpha is independent of the colour multipliers.
        wear=nodes['V48 · Coating and wear']
        touch=nodes.new('ShaderNodeMixRGB')
        touch.label='Wiped bead'
        touch.inputs[2].default_value=(.372,.317,.259,1.)
        touch.location=wear.location.x-415,wear.location.y+395
        tree.links.new(old.outputs[0],touch.inputs[1])
        tree.links.new(im_node.outputs['Alpha'],touch.inputs[0])
        tree.links.new(touch.outputs[0],wear.inputs[1])
    return mat


def apply():
    plate=texture('TJ • V48 • Nose rubber','V48-rubber.png')
    assert tuple(plate.size)==(1024,768)
    plate.alpha_mode='CHANNEL_PACKED'
    mats=[]
    changed=[]
    for side in 'LR':
        o=get('Front_'+side+'Tyre')
        assert o.parent.name=='CTRL_TJ_FrontWheel_'+side
        assert [m.name for m in o.data.materials]==PAINTS
        attribute(o,UV,project(o,side))
        if not mats:mats=[copy(m,plate) for m in o.data.materials]
        for i,mat in enumerate(mats):o.data.materials[i]=mat
        changed.append(o.name)
    return dict(parts=changed,materials=[q.name for q in mats],uv=UV,map=plate.name)
