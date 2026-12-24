"""V14 · Stepped appearance of the diagonal behind the nose leg.

Compare AW 00:30, f01134 and the AFP 13 February 2025 photograph.
The dark fine line, lower narrow strip and pale section are visible.
All hidden terminations, colours, offsets and lengths are visual choices
in the existing game mesh. No mechanical model is intended.
"""
import bpy
from mathutils import Vector as V
from nose_leg import Relief,slab

def colour(name,rgb,rough,metal):
    m=bpy.data.materials.new('M_TJ_V14_'+name)
    m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF'].inputs
    b['Base Color'].default_value=m.diffuse_color=(*rgb,1.)
    b['Metallic'].default_value=m.metallic=metal
    b['Roughness'].default_value=m.roughness=rough
    return m

def apply():
    s=bpy.context.scene
    assert bpy.app.background and s.frame_current==1
    brace=s.objects['SM_TJ_FrontBrace']
    root=s.objects['TJ • Root']
    body=brace.data
    assert body.users==1 and len(body.vertices)==552
    assert brace.active_material.name=='M_TJ_V1_Brace'
    assert brace.material_slots[0].link=='OBJECT'
    assert len(body.materials)==4
    T=root.matrix_world.inverted()@brace.matrix_world
    c=sum((T@v.co for v in body.vertices[:24]),V())/24
    assert (c-V((2.608,0.,1.085))).length<.00001
    d=V((-.563,0.,.334)).normalized()
    across=V((0,1,0))
    down=d.cross(across)
    def at(t,h=0,y=0):
        return c+t*d+h*down+y*across
    a=Relief()
    # Existing dark casting, bright edges and painted collar use the
    # V3 finishes. The larger face gets a blue-grey satin response.
    sleeve=body.materials[3]
    assert sleeve.name=='M_TJ_V3_NoseLeg_SleeveBody' and sleeve.users==1
    b=sleeve.node_tree.nodes['Principled BSDF'].inputs
    b['Base Color'].default_value=sleeve.diffuse_color=(.449,.475,.472,1.)
    b['Metallic'].default_value=sleeve.metallic=.29
    b['Roughness'].default_value=sleeve.roughness=.455
    body.materials.append(colour('SideGrey',(.150,.18,.194),.405,.33))
    body.materials.append(colour('LowerStrip',(.245,.268,.272),.495,.32))
    body.materials.append(colour('Cord',(.028,.031,.030),.61,.16))
    body.materials.append(colour('SmallInk',(.507,.476,.366),.541,.14))
    def tube(profile,shift=0,side=0,n=24):
        a.sweep([at(t,shift,side) for t,r,k in profile],[r for t,r,k in profile],
                [k for t,r,k in profile[:-1]],n)
    # Short neck, turned lip, longer pale sleeve, much thinner dark body.
    tube([(0,.022,1),(.005,.024,1),(.072,.024,4),
          (.079,.026,1),(.084,.030,2),(.089,.0355,2),(.095,.0355,1),
          (.099,.034,1),(.102,.0375,2),(.106,.038,3),(.259,.0375,2),
          (.262,.0395,3),(.268,.0395,1),(.272,.035,1),(.278,.032,4),
          (.421,.0317,4),(.431,.032,1),(.433,.034,2),(.435,.034,4),
          (.444,.034,1),(.446,.032,4),(.571,.032,1),(.575,.035,3),
          (.587,.035,4),(.589,.032,4),(.663,.031,1),(.672,.026,0)],n=28)
    # The narrow silhouette below the diagonal is separated by daylight.
    # Give it a rolled edge and stagger two short bright attachments.
    slab(a,at(.111,.065),at(.653,.065),.0288,.0044,5,.0017,end=.82)
    slab(a,at(.120,.0691),at(.643,.0691),.022,.00135,4,.00088,end=.96)
    for sg in (-1,1):
        slab(a,at(.118,.062,sg*.0275),at(.637,.062,sg*.0228),
             .0017,.003,2,.0009,end=.87)
    for t in (.263,.579):
        slab(a,at(t,.026),at(t+.002,.066),.0083,.0054,2,.0014,end=1.23)
    # Upper line leaves the pale sleeve with a short upturn. Its exact
    # route behind the shoulder is lost in the reference shadow.
    a.sweep([at(t,h,.012) for t,h in [(.149,-.031),(.149,-.055),
             (.151,-.060),(.157,-.062),(.159,-.062),(.397,-.059),
             (.512,-.058),(.538,-.057),(.544,-.055),(.552,-.026)]],
             [.0033]*10,6,10)
    tube([(.163,.0044,1),(.165,.0050,2),(.181,.0050,1),(.183,.0042,0)],-.062,.012,10)
    tube([(.392,.0046,1),(.395,.0051,2),(.411,.0051,1),(.414,.0048,0)],-.059,.012,10)
    slab(a,at(.404,-.055,.012),at(.410,-.029,.011),
         .0041,.0028,1,.0011)
    # One faint oblong seen on the near side of the V07 shot.
    slab(a,at(.316,.001,-.0316),at(.365,.001,-.0316),
         .0011,.005,7,.00063)
    local=T.inverted()
    body.clear_geometry()
    body.from_pydata([local@p for p in a.points],[],[r[0] for r in a.faces])
    uv=body.uv_layers.get('UV_Base') or body.uv_layers.new(name='UV_Base')
    for poly,(_,slot,smooth) in zip(body.polygons,a.faces,strict=True):
        poly.use_smooth=smooth
        poly.material_index=slot
        axis=max(range(3),key=lambda j:abs(poly.normal[j]))
        for i in poly.loop_indices:
            v=body.vertices[body.loops[i].vertex_index].co
            uv.data[i].uv=((v[(axis+1)%3]+1.)*.20,(v[(axis+2)%3]+1.)*.20)
    field=body.attributes.get('V1_BracePaint')
    if field is None:
        field=body.attributes.new('V1_BracePaint','FLOAT_VECTOR','POINT')
    for item,p in zip(field.data,a.points,strict=True):
        v=p-c
        item.vector=(v.dot(d),v.y,.5+v.dot(down))
    body.update()
    assert not body.validate() and brace.active_material.name=='M_TJ_V1_Brace'
    return dict(source=['AW_00-30','f01134','AFP 2025-02-13'],point=list(c),parts=len(a.points),
                note='Static silhouette on the original animated object. Narrow line and edge strap are approximations.')
