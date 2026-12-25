"""V44 · reduce the pale hook behind the dark taper and soften the front corner."""
import bpy
from mathutils import Vector
from cutline import get


def tip_shade():
    m=bpy.data.materials['M_TJ_V43_ShoulderTip']
    assert m.users==2
    nt=m.node_tree
    link=nt.links.new
    bs=nt.nodes['Principled BSDF'].inputs
    socket=bs['Base Color']
    old=socket.links[0].from_socket
    def node(kind,id,x,y):
        n=nt.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.name=n.label='V44 · '+id
        return n
    uv=node('UVMap','Tip coordinates',-1140,-662)
    uv.uv_map='UV_Base'
    xyz=node('SeparateXYZ','Tip length',-920,-662)
    link(uv.outputs[0],xyz.inputs[0])
    fade=node('MapRange','Dark corner',-682,-662)
    fade.interpolation_type='SMOOTHSTEP'
    link(xyz.outputs[0],fade.inputs[0])
    for i,x in enumerate((1.549,1.572)):
        fade.inputs[1+i].default_value=.014+.972*(x-.409)/(1.643-.409)
    fade.inputs[3].default_value=.095
    fade.inputs[4].default_value=.976
    c=node('MixRGB','Fade into the side',-434,-524)
    link(fade.outputs[0],c.inputs[0])
    c.inputs[1].default_value=(.029,.05,.066,1.)
    link(old,c.inputs[2])
    link(c.outputs[0],socket)


def quiet(side):
    ob=get('ShoulderRamp_'+side)
    mesh=ob.data
    assert mesh.has_custom_normals and len(mesh.vertices)==1050
    n=[u.vector.copy()for u in mesh.corner_normals]
    # The original bright edge continued well past the end of
    # the wedge in the V43 grazing cameras. Compress the last ribs
    # into the existing cheek. The visible dark area remains fixed.
    changed=0
    for v in mesh.vertices:
        row,j=divmod(v.index,15)
        if row>=8:continue
        f=(.0,.0,.18,.43,.67,.62,.45,.175)[row]
        a=(.15,.51,.83,.95,1.,1.,1.,1.,1.,.96,.77,.49,.25,.04,0.)[j]
        if a*f:
            v.co.z-=.0081*f*a
            changed+=1
    for f in mesh.polygons:
        i,k=divmod(f.index,14)
        if i>=8:continue
        if f.material_index==1:f.material_index=0
        for j in f.loop_indices:
            r,c=divmod(mesh.loops[j].vertex_index,15)
            if r>=8 or c>=13:continue
            w=(.25,.46,.76,.867,.863,.884,.766,.493)[r]
            mix=min(1.,(c+1)/4,(13-c)/4)
            target=Vector((.099,.359 if side=='L'else -.359,.933)).normalized()
            n[j]=n[j].lerp(target,w*mix).normalized()
    mesh.update()
    mesh.normals_split_custom_set(n)
    return dict(vertices=changed,name=ob.name,rows=70,columns=15)


def apply():
    tip_shade()
    return {k:quiet(k)for k in 'LR'}
