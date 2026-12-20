"""A small, folded dark collar under the existing centre stick.
U2 confirms a dark mass. Individual creases are illustrative.
"""
from math import cos,sin,pi
from mathutils import Vector
from drape import matrix,part,record
from parts import srgb

def apply():
    ob=part('Boot');mesh=ob.data
    assert len(mesh.vertices)==252 and not ob.modifiers and len(ob.material_slots)==1
    xyz=record(ob);local=matrix(ob).inverted()
    # Keep both mating rings and the band still. Alter mid-ring creases only.
    weights=(0.,0.,.58,1.,.74,.31,0.)
    for i,w in enumerate(weights):
        if w==0:continue
        for j in range(36):
            ix=36*i+j;q=xyz[ix]
            phase=j*pi/18
            radial=.00186*w*(sin(5*phase+.8+.19*i)-.48*cos(8*phase+.2))
            p=q+Vector((cos(phase)*radial,sin(phase)*radial,w*(.00132*cos(5*phase-.22*i)+.00068*sin(3*phase+.87))))
            mesh.vertices[ix].co=local@p
    mesh.update()
    m=ob.material_slots[0].material
    assert m.name=='M_TJ_Study_Gaiter'
    nodes=m.node_tree.nodes;sh=nodes['Principled BSDF']
    tint=nodes['Color Ramp'].color_ramp
    for point,value in zip(tint.elements,('212324','35393b')):point.color=srgb(value)
    m.diffuse_color=srgb('282c30')
    nodes['Noise Texture'].inputs['Scale'].default_value=383
    nodes['Bump'].inputs['Distance'].default_value=.000307
    sh.inputs['Specular IOR Level'].default_value=.375
    sh.inputs['Roughness'].default_value=.455
    return dict(mesh=ob.name,unchanged_rings=[0,1,6],roughness=.455,colour='282c30')
