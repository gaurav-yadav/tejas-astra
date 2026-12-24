"""V3 · Turn the side-view painted highlight into a stepped silhouette.
AW f01134 locates the change in value. Widths and depth are visual estimates.
Keep the old brace and its local animation. Everything sits inside its old hull.
"""
import bpy
from mathutils import Vector
from nose_leg import Relief, finish


def reshape(obj,root,part,materials):
    mesh=obj.data
    assert mesh.users==1 and len(mesh.vertices)==32 and len(mesh.materials)==1
    assert mesh.uv_layers.active.name=='UV_Base'
    local=obj.matrix_world.inverted() @ root.matrix_world
    mesh.clear_geometry()
    mesh.from_pydata([local @ p for p in part.points],[],[f[0] for f in part.faces])
    if not mesh.uv_layers:mesh.uv_layers.new(name='UV_Base')
    uv=mesh.uv_layers['UV_Base']
    for slot in materials:mesh.materials.append(slot)
    for face, (_,index,smooth) in zip(mesh.polygons,part.faces,strict=True):
        face.material_index=index
        face.use_smooth=smooth
        proj=max(range(3),key=lambda i:abs(face.normal[i]))
        for loop in face.loop_indices:
            v=part.points[mesh.loops[loop].vertex_index]
            uv.data[loop].uv=(.25*(v[(proj+1)%3]+.5),.25*(v[(proj+2)%3]+.5))
    mesh.update()
    assert not mesh.validate()


def apply():
    s=bpy.context.scene
    assert s.frame_current==1
    root=s.objects['TJ • Root']
    brace=s.objects['SM_TJ_FrontBrace']
    assert brace.material_slots[0].link=='OBJECT' and brace.active_material.name=='M_TJ_V1_Brace'
    assert brace.parent==s.objects['CTRL_TJ_FrontSupport']
    T=root.matrix_world.inverted()@brace.matrix_world
    pts=[T@p.co for p in brace.data.vertices]
    c=sum(pts[:16],Vector())/16
    span=sum(pts[16:],Vector())/16-c
    d=span.normalized()
    down=d.cross(Vector((0,1,0)))
    assert abs(span.length-.70589)<.001
    # Keep the existing shader on the dark barrel. Reduce the end section
    # to let a visible neck of the stem run into the rim of the sleeve.
    # distance along the existing model, outside radius, paint towards next
    bands=[(0,.028,1),(.004,.032,1),(.068,.032,2),
           (.074,.032,1),(.078,.039,1),(.088,.039,3),
           (.090,.049,2),(.094,.055,2),(.107,.055,1),(.111,.052,3),
           (.118,.051,3),(.245,.050,2),(.249,.055,3),
           (.262,.055,1),(.266,.049,1),(.273,.049,0),(.470,.049,1),
           (.475,.049,2),(.481,.050,3),(.491,.050,1),(.497,.048,0),
           (span.length-.004,.048,0),(span.length,.044,0)]
    part=Relief()
    part.sweep([c+t*d for t,r,k in bands],[r for t,r,k in bands],
               [k for t,r,k in bands[:-1]],24)
    materials=[finish('SleeveDark',(.05,.057,.063),.50,.42),
               finish('SleeveRim',(.49,.47,.412),.62,.29),
               finish('SleeveBody',(.282,.295,.271),.43,.39)]
    reshape(brace,root,part,materials)
    mesh=brace.data
    field=mesh.attributes.get('V1_BracePaint')
    if field is None:field=mesh.attributes.new(name='V1_BracePaint',type='FLOAT_VECTOR',domain='POINT')
    for i,p in enumerate(part.points):
        v=p-c
        field.data[i].vector=(v.dot(d),v.y,.5+v.dot(down))
    assert brace.active_material.name=='M_TJ_V1_Brace'
    return dict(changed=brace.name,source='f01134',max_radius=max(v[1] for v in bands),
                note='Original movement and existing brace paint retained above the collar. No extra extendable parts.')
