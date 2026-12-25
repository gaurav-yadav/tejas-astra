"""V68 · Reshape the two shoulders at the lower hoods in #48.

Move individual rings of the saved shell in coordinates relative to its
curved seat. Keep every face and UV. The lip angle, shade and the length of
the return are game-art judgements from 0100, 0104, f02530 and 0841.
"""
from mathutils import Vector
import bpy
import bmesh
from cutline import get
from scoops import Surface


def hood(skin,side,sign):
    ob=get('BackInlet_'+side)
    g=ob.data
    assert ob.matrix_local.is_identity and len(g.vertices)==332 and g.users==1
    assert len(g.polygons)==352 and len(g.materials)==5
    for i in range(330):
        v=g.vertices[i]
        x,y,z=v.co
        u=sign*y
        h=z-skin.crown(x,y)
        # The lower edge is a fine shadow ahead of a slanted face.
        # Draw the upper rim aft, preserving the return at the foot.
        w=min(1.,max(0.,(-x-2.427)/.165))
        crown=max(0.,h)/.046
        xx=-2.419+(x+2.423)*.90-.017*crown-.073*w*w*(u-.754)
        yy=sign*(.753+(u-.754)*(.98-.21*w))
        zz=skin.crown(xx,yy)+h*(.94-.123*w)-.0029*w**6
        v.co=xx,yy,zz
    for i,k in ((330,0),(331,14)):
        g.vertices[i].co=sum((g.vertices[k*22+j].co for j in range(22)),Vector())/22.
    # Reduce the bright band. Carry the dark lining into the turned
    # edge, keeping the fine upper line visible in a raking view.
    uv=g.uv_layers['UV_Base']
    for i,p in enumerate(g.polygons[:308]):
        us=[uv.uv[j].vector.x for j in p.loop_indices]
        assert abs(min(us)-(.02+.030*(i%22)))<1.e-5
        run=i//22
        if run<9:p.material_index=1
        elif run in (9,10):p.material_index=3
    g.update()
    assert not g.validate()
    bm=bmesh.new()
    bm.from_mesh(g)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    volume=bm.calc_volume(signed=True)
    assert volume>0
    bm.free()
    return dict(vertices=len(g.vertices),volume=volume)


def finish():
    # The original bright lip finish is local to these two objects.
    # Reuse it for the blue-grey flank below the upper ridge.
    mat=bpy.data.materials['M_TJ_V6_HoodLip']
    assert mat.users==2
    assert all(get('BackInlet_'+s).data.materials[1]==mat for s in 'LR')
    colour=(.065,.091,.102)
    rough=.752
    mat.roughness=rough
    mat.diffuse_color=(*colour,1.)
    mat.metallic=.115
    nodes=mat.node_tree.nodes
    base=nodes['Principled BSDF']
    base.inputs['Specular IOR Level'].default_value=.247
    for n in ('Base Color','Roughness','Metallic'):
        base.inputs[n].default_value={'Base Color':mat.diffuse_color,'Roughness':rough,'Metallic':.115}[n]
    for name,d in (('Base Color',.077),('Roughness',.048)):
        ramp=base.inputs[name].links[0].from_node.color_ramp
        for e,f in zip(ramp.elements,(-1.,1.),strict=True):
            values=[v*(1.+f*d) for v in colour] if name=='Base Color' else [rough-d*f]*3
            e.color=(*values,1.)

    # The first part of each packed UV strip runs up the outer cheek.
    # Blend through the bend instead of changing coats at a row of faces.
    connect=mat.node_tree.links.new
    uv=nodes.new('ShaderNodeUVMap')
    uv.location=(-1490,707)
    uv.uv_map='UV_Base'
    axis=nodes.new('ShaderNodeSeparateXYZ')
    axis.location=(-1210,724)
    connect(uv.outputs[0],axis.inputs[0])
    tint=nodes.new('ShaderNodeValToRGB')
    tint.location=(-957,704)
    tint.label='V68 · Turn across the cheek'
    connect(axis.outputs[0],tint.inputs[0])
    ramp=tint.color_ramp
    ramp.interpolation='EASE'
    ramp.elements[0].position=.065
    ramp.elements[1].position=.224
    ramp.elements[1].color=(.89,.89,.89,1.)
    ramp.elements.new(.415).color=(.89,.89,.89,1.)
    ramp.elements.new(.582).color=(0.,0.,0.,1.)
    for i,(name,rgba) in enumerate([('Base Color',(.171,.211,.227,1.)),
                                    ('Roughness',(.533,.533,.533,1.))]):
        mix=nodes.new('ShaderNodeMixRGB')
        mix.location=(-435,643-241*i)
        mix.label='V68 · Upper bend '+name
        mix.inputs[2].default_value=rgba
        connect(tint.outputs[0],mix.inputs[0])
        target=base.inputs[name]
        connect(target.links[0].from_socket,mix.inputs[1])
        connect(mix.outputs[0],target)


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    finish()
    skin=Surface([get('Body')])
    return {side:hood(skin,side,sign) for side,sign in [('L',1),('R',-1)]}
