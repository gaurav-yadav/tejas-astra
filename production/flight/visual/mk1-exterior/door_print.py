"""V21 • Reposition the old marking, place restrained local wear on it.

The original user-selectable identity texture is retained. The last field
is gated by the existing artwork opacity. Different markings or blank
covers therefore do not leave the old numeral in the paint.
"""
from math import cos,sin,radians
import bpy
import coating
from cutline import get,interp
from door_satin import FILE,RECT

MAP='UV_V21_Rim'


def locate(ob,sg):
    m=ob.data
    a=radians(27)
    assert len(m.vertices)==690 and len(m.uv_layers)==3
    uv=m.uv_layers['UV_Covers'].data
    for p in m.polygons:
        if p.material_index:continue
        for i in p.loop_indices:
            x,y,_=m.vertices[m.loops[i].vertex_index].co
            u,v=abs(y)-.592,x+1.149
            u,v=1.392*u+.101*v,.946*v-.089*u
            xx=sg*(.728+u*cos(a)-v*sin(a))
            yy=.947+u*sin(a)+v*cos(a)
            uv[i].uv=((xx+1.6)/3.2,(yy-.333)/1.6)
    edge=[(abs(m.vertices[j*23].co.y),m.vertices[j*23].co.x)for j in range(15)]
    def put(face,points):
        return [((x-interp(edge,abs(y))-RECT[0])/RECT[2],
                 1.-(abs(y)+(.70 if sg<0 else 0.)-RECT[1])/RECT[3])for x,y,z in points]
    coating.attribute(ob,MAP,put)
    m.update()


def apply():
    s=bpy.context.scene
    s.frame_set(337)
    bpy.context.view_layer.update()
    left,right=(get('MainDoor_'+sd)for sd in 'LR')
    mat=left.data.materials[0]
    assert mat.users==2 and right.data.materials[0]==mat and mat.name=='M_TJ_V2Lower_DoorDigits'
    g=mat.node_tree
    link=g.links.new
    nodes=g.nodes
    original=nodes['Mix (Legacy).001']
    assert original.inputs[0].links[0].from_node==nodes['Math']
    assert original.inputs[2].links[0].from_node.image.name=='TJ • Covers • LA-5097'
    locate(left,1)
    locate(right,-1)
    base=nodes['Principled BSDF']
    origin=min(n.location.y for n in nodes)-491.
    image=coating.texture('TJ • V21 • Door finish',FILE)
    image.alpha_mode='CHANNEL_PACKED'
    def new(kind,name,x,y):
        n=nodes.new('ShaderNode'+kind)
        n.name=n.label='V21 · '+name
        n.location=base.location.x+228*x,origin+252*y
        n.width=183
        return n
    def source(val,to):
        if hasattr(val,'node'):link(val,to)
        else:to.default_value=val
    def math(op,tag,x,y,val,scale):
        n=new('Math',tag,x,y);n.operation=op
        source(val,n.inputs[0])
        source(scale,n.inputs[1])
        return n.outputs[0]
    def cover(to,op,tag,x,y,factor,b):
        n=new('MixRGB',tag,x,y);n.blend_type=op
        source(factor,n.inputs[0])
        link(to.links[0].from_socket,n.inputs[1])
        source(b,n.inputs[2])
        link(n.outputs[0],to)
    uv=new('UVMap','Two rims',-9,0);uv.uv_map=MAP
    data=new('TexImage','Edge and paint',-8,0)
    data.image=image
    data.interpolation='Linear'
    data.extension='EXTEND'
    link(uv.outputs[0],data.inputs[0])
    sep=new('SeparateColor','Return details',-7,0)
    link(data.outputs[0],sep.inputs[0])
    tone,finish,height=sep.outputs[:3]
    worn=data.outputs['Alpha']
    f=math('MULTIPLY','Scattered ink',-6,1.34,worn,.468)
    ink=original.inputs[2]
    cover(ink,'MULTIPLY','Dense paint',-5,1.52,.516,(.204,.218,.239,1.))
    cover(ink,'MIX','Polished patches',-4,1.52,f,(.202,.228,.234,1.))
    edge=math('MULTIPLY','Rim contrast',-5,.34,tone,255./168.)
    cover(base.inputs['Base Color'],'MULTIPLY','Short breaks',-1,.34,.94,edge)
    offset=math('SUBTRACT','Surface key',-6,-.97,finish,128./255.)
    scatter=math('MULTIPLY','Edge light',-5,-.97,offset,.578)
    rough=base.inputs['Roughness']
    sheen=math('MULTIPLY','Dry and bright ink',-6,-2.05,worn,-.223)
    inked=math('ADD','Dense to scuffed',-5,-2.05,sheen,-.141)
    dark=math('MULTIPLY','Follow markings',-4,-2.05,inked,original.inputs[0].links[0].from_socket)
    total=math('ADD','Two effects',-3,-.97,scatter,dark)
    reflect=math('ADD','Satin',-1,-.97,total,rough.links[0].from_socket)
    reflect.node.use_clamp=True
    link(reflect,rough)
    relief=new('Bump','Return',-1,-2.19)
    relief.inputs['Strength'].default_value=.385
    relief.inputs['Distance'].default_value=.0036
    normal=base.inputs['Normal']
    link(normal.links[0].from_socket,relief.inputs['Normal'])
    link(height,relief.inputs['Height'])
    link(relief.outputs[0],normal)
    s.frame_set(1)
    return dict(parts=[left.name,right.name],map=MAP,finish=image.name,keep='UV_Covers')
