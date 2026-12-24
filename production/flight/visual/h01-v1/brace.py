"""f01134. Low sleeve and fine longitudinal glints painted on the H01 brace.

The first raised strips met the old post in the folded pose. Keep the same
side landmarks but use a local finish. This changes no shape, rig or key.
"""
from mathutils import Vector
import bpy


def apply():
    scene = bpy.context.scene
    assert scene.frame_current == 1
    brace = scene.objects["SM_TJ_FrontBrace"]
    mesh = brace.data
    assert len(mesh.vertices)==32 and mesh.users==1 and len(mesh.materials)==1
    assert brace.material_slots[0].link=='OBJECT' and brace.active_material.name=="M_TJ_V03_GearMetal"
    root = scene.objects["TJ • Root"]
    to_root = root.matrix_world.inverted() @ brace.matrix_world
    pts = [to_root @ v.co for v in mesh.vertices]
    foot = sum(pts[:16],Vector()) / 16
    axis = (sum(pts[16:],Vector()) / 16 - foot).normalized()
    assert (foot-Vector((2.608,0,1.085))).length < .001
    side = Vector((0,1,0))
    down = axis.cross(side)
    field = mesh.attributes.new(name='V1_BracePaint',type='FLOAT_VECTOR',domain='POINT')
    for i,p in enumerate(pts):
        v=p-foot
        field.data[i].vector=(v.dot(axis),v.dot(side),.5+v.dot(down))
    mat=bpy.data.materials.new('M_TJ_V1_Brace')
    mat.use_nodes=True
    mat.diffuse_color=(.17,.206,.225,1.)
    brace.material_slots[0].material=mat
    tree=mat.node_tree
    nodes=tree.nodes
    link=tree.links.new
    shader=nodes['Principled BSDF']
    shader.inputs['Metallic'].default_value=.57
    shader.inputs['Roughness'].default_value=.31
    def node(kind,x,y):
        n=nodes.new("ShaderNode"+kind)
        n.location=(x,y)
        return n
    attr=node('Attribute',-1510,90)
    attr.attribute_name=field.name
    sep=node('SeparateXYZ',-1310,90)
    link(attr.outputs['Vector'],sep.inputs[0])
    def ramp(key,marks,y):
        n=node('ValToRGB',-1040,y)
        link(sep.outputs[key],n.inputs[0])
        bar=n.color_ramp
        bar.interpolation='LINEAR'
        bar.elements.remove(bar.elements[1])
        for i,(t,v) in enumerate(marks):
            q=bar.elements.new(t) if i else bar.elements[0]
            q.position=t
            q.color=(*v,1.)
        return n.outputs['Color']
    dark=(.063,.092,.112)
    line=(.435,.454,.437)
    base=tuple(mat.diffuse_color[:3])
    sleeve=(.52,.53,.50)
    off=(0.,0.,0.)
    on=(1.,1.,1.)
    # Distances describe the model only, chosen visually against the side crop.
    face=ramp('X',[(.096,base),(.099,dark),(.104,dark),(.106,sleeve),(.168,sleeve),
                   (.170,dark),(.176,dark),(.179,base)],420)
    edge=ramp('Z',[(.455,dark),(.472,dark),(.474,line),(.480,line),(.483,dark),
                   (.506,dark),(.508,line),(.513,line),(.515,dark),(.531,dark),(.536,base)],115)
    mask=ramp('X',[(.175,off),(.178,on),(.467,on),(.470,off)],-176)
    outer=ramp('Y',[(.019,off),(.032,on)],-464)
    def mix(a,b,f,x,y):
        n=node('MixRGB',x,y)
        link(f,n.inputs[0])
        if isinstance(a,tuple):n.inputs[1].default_value=(*a,1.)
        else:link(a,n.inputs[1])
        link(b,n.inputs[2])
        return n.outputs[0]
    paint=mix(face,edge,mask,-651,100)
    link(mix(base,paint,outer,-419,100),shader.inputs['Base Color'])
    return dict(object=brace.name,material=mat.name,source="f01134",
                note="Port-side paint only. Fine edge breaks and contrast estimated.")
