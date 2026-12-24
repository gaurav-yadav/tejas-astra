"""Visible angled return at the nose wheel. Side projection from AW f01134.
Use the existing carrier and two curve endpoints. Hidden depth, the far side,
the little raised facet and the paint split are provisional visual choices.
"""
import bpy
import math
import numpy as np
from mathutils import Vector
from links import Detail, unit


def relief(elbow, top):
    detail = Detail()
    # A small button with a light-catching rim at the meeting point.
    a = np.arange(16) * math.tau/16
    circle = np.stack((np.cos(a), np.zeros(16), -np.sin(a)), axis=1)
    profile = ((-.015, .017),(.012, .017),(.016, .014),(.016, .010),
               (.020, .008),(.020, .0045),(.018, .004))
    detail.loft([elbow + (0,y,0) + r*circle for y,r in profile],
                bands=[(0,True),(1,True),(0,False),(1,True),(1,False),(2,False)])
    # Thin clipped metal rectangle following the top part of the diagonal.
    d = unit(top-elbow)
    b = unit(np.cross((0,1,0),d))
    c = np.cross(d,b)
    def section(t,w,h):
        centre = elbow + t*d - .010*b
        return [centre + s*w*b + u*h*c for s,u in ((-1,-1),(1,-1),(1,1),(-1,1))]
    detail.loft([section(.022,.014,.013),section(.025,.017,.016),
                 section(.054,.017,.016),section(.057,.014,.013)],finish=1)
    return detail


def apply():
    scene = bpy.context.scene
    root = scene.objects['TJ • Root']
    assert scene.frame_current == 1
    carrier = scene.objects['CTRL_TJ_FrontCarrier']
    local = carrier.matrix_world.inverted() @ root.matrix_world
    paints = [bpy.data.materials['M_TJ_V1_Joint'+x] for x in ('Cast','Rim','Shadow')]
    shell = bpy.data.materials['M_TJ_V01_PolishedBands']
    changes=[]
    points=[]
    faces=[]
    for side,sign in (('L',1),('R',-1)):
        elbow = np.array([2.529, .062, .687])
        def part(k):
            obj = scene.objects['SM_TJ_'+k+'_'+side]
            assert obj.parent==carrier and obj.data.users==1
            return obj
        for name,idx,radius,material in [('UpperFork',0,.014,paints[0]),('ForkStay',1,.009,paints[1])]:
            ob=part(name)
            u=ob.data
            assert len(u.splines)==1 and len(u.splines[0].points)==2
            mat=ob.matrix_world.inverted() @ root.matrix_world
            point=u.splines[0].points[idx]
            assert (mat.inverted()@point.co.xyz-Vector((2.559,sign*.051,.784))).length<.001
            point.co.xyz=mat@Vector((elbow[0],sign*elbow[1],elbow[2]))
            u.bevel_depth=radius
            u.materials[0]=material
            changes.append(ob.name)
        for name,mat in [('Fork',shell),('ForkEdge',paints[0])]:
            ob=part(name)
            ob.data.materials[0]=mat
            changes.append(ob.name)
        accent=relief(elbow,np.array([2.646,.041,.852]))
        off=len(points)
        points.extend(local@Vector((x,sign*y,z)) for x,y,z in accent.vertices)
        for ring,slot,smooth in accent.faces:
            indices=[off+i for i in ring]
            faces.append((indices if sign>0 else indices[::-1],slot,smooth))
    name='SM_TJ_V1_ForkTrim'
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(points,[],[f for f,_,_ in faces])
    for mat in paints:mesh.materials.append(mat)
    for p,(_,slot,smooth) in zip(mesh.polygons,faces):
        p.material_index=slot
        p.use_smooth=smooth
    mesh.update()
    assert not mesh.validate()
    obj=bpy.data.objects.new(name,mesh)
    obj.parent=carrier
    part('Fork').users_collection[0].objects.link(obj)
    return dict(edited=changes, added=name, photo="AW f01134", note="The visible angle follows the left lower outline. Both sides, thickness and hardware relief estimated.")
