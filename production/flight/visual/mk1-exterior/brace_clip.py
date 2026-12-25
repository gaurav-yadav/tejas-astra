"""V53 · Folded lip and small pale tab on the narrow nose diagonal.

Read the free tip from AW f01134 and guide 07. The back and depth of
the tab are local visual estimates. Preserve the sleeve, upper line,
letter patch and the existing single-object animation.
"""
import bpy
from mathutils import Vector as V
from nose_leg import Relief, slab


def apply():
    scene=bpy.context.scene
    assert scene.frame_current==1 and bpy.app.background
    ob=scene.objects['SM_TJ_FrontBrace']
    root=scene.objects['TJ • Root']
    mesh=ob.data
    assert len(mesh.vertices)==1192 and len(mesh.materials)==8 and mesh.users==1
    assert not ob.modifiers and ob.material_slots[0].link=='OBJECT'
    assert ob.active_material.name=='M_TJ_V1_Brace'
    assert [v.name for v in mesh.uv_layers]==['UV_Base']
    T=root.matrix_world.inverted()@ob.matrix_world
    c=sum((T@v.co for v in mesh.vertices[:28]),V())/28
    assert (c-V((2.608,0.,1.085))).length<.00001
    d=V((-.563,0.,.334)).normalized()
    across=V((0,1,0))
    down=d.cross(across)
    def at(t,h=0,y=0):
        return c+t*d+h*down+y*across

    # Replace only the four overlapping strip shells and two old straps.
    # Store unaffected coordinates, vector paint and face corners verbatim.
    keep=[*range(756),*range(948,1192)]
    idx={old:new for new,old in enumerate(keep)}
    front=[mesh.vertices[i].co.copy() for i in keep]
    attr=mesh.attributes['V1_BracePaint']
    field=[tuple(attr.data[i].vector) for i in keep]
    uv=mesh.uv_layers['UV_Base']
    saved=[]
    for f in mesh.polygons:
        if f.vertices[0] in idx:
            corners=[tuple(uv.data[i].uv) for i in f.loop_indices]
            saved.append((tuple(idx[j] for j in f.vertices),f.material_index,f.use_smooth,corners))
        else:
            assert not any(j in idx for j in f.vertices)
    a=Relief()

    # Single formed strip with a darker inset on its underside and bright
    # shoulders. A small dark rolled end shows against daylight.
    cross=[(.89,.8,5),(.76,.8,4),(.69,.48,4),(-.69,.48,4),
           (-.76,.8,5),(-.89,.8,2),(-1,.42,3),(-1,-.57,2),
           (-.87,-.92,5),(.87,-.92,2),(1,-.57,3),(1,.42,2)]
    n=len(cross)
    for i,(t,h,w,r,cap) in enumerate([
        (.111,.068,.022,.0046,None),(.113,.068,.027,.007,1),
        (.118,.068,.0288,.0079,1),(.120,.068,.0288,.0072,4),
        (.255,.068,.0278,.0077,None),(.568,.068,.0245,.0075,None),
        (.647,.068,.023,.007,None),(.653,.068,.022,.005,4)
    ]):
        for j,(y,z,paint) in enumerate(cross):
            a.points.append(at(t,h+z*r,w*y))
            if i:
                lo=(i-1)*n
                k=(j+1)%n
                a.faces.append(((lo+j,lo+k,lo+n+k,lo+n+j),paint if cap is None else cap,False))
    a.faces.append((tuple(reversed(range(n))),1,False))
    a.faces.append((tuple(range(len(a.points)-n,len(a.points))),5,False))
    # The arm broadens at each round contact. Reuse the small warm
    # highlight and grey paint already on this object.
    for s in (-1,1):
        slab(a,at(.264,.001,s*.038),at(.266,.066,s*.027),
             .0049,.0059,3,.00165,end=.92)
        for t,h,profile in (
            (.264,.002,[(.031,.009),(.040,.0118),(.043,.012),(.0455,.01),
                         (.046,.0069),(.0453,.0053),(.0453,.0034),(.0443,.0026)]),
            (.266,.065,[(.020,.007),(.028,.0086),(.031,.0086),(.033,.0073),
                         (.0334,.005),(.0328,.0038),(.0328,.0026),(.032,.002)])):
            p=at(t,h)
            a.boss(p.x,p.z,s,profile,[4,3,2,7,2,4,1],14)
    slab(a,at(.579,.026),at(.581,.067),.009,.0056,2,.00155,end=1.22)
    local=T.inverted()
    j=len(front)
    faces=saved+[(tuple(j+k for k in f),slot,smooth,None) for f,slot,smooth in a.faces]
    mesh.clear_geometry()
    mesh.from_pydata(front+[local@p for p in a.points],[],[f[0] for f in faces])
    uv=mesh.uv_layers.get('UV_Base') or mesh.uv_layers.new(name='UV_Base')
    for poly,(_,slot,smooth,corners) in zip(mesh.polygons,faces,strict=True):
        poly.material_index=slot
        poly.use_smooth=smooth
        axis=max(range(3),key=lambda k:abs(poly.normal[k]))
        for k,i in enumerate(poly.loop_indices):
            v=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=corners[k] if corners else ((v[(axis+1)%3]+1.)*.20,(v[(axis+2)%3]+1.)*.20)
    attr=mesh.attributes.get('V1_BracePaint')
    if attr is None:
        attr=mesh.attributes.new('V1_BracePaint','FLOAT_VECTOR','POINT')
    for p in a.points:
        v=p-c
        field.append((v.dot(d),v.y,.5+v.dot(down)))
    for item,x in zip(attr.data,field,strict=True):
        item.vector=x
    mesh.update()
    assert not mesh.validate() and ob.active_material.name=='M_TJ_V1_Brace'
    assert all(tuple(v.co)==tuple(p) for v,p in zip(mesh.vertices[:j],front,strict=True))
    assert all(tuple(item.vector)==p for item,p in zip(attr.data[:j],field[:j],strict=True))
    return dict(unchanged_points=j,unchanged_faces=len(saved),strip=[j,j+8*n],
                vertices=len(mesh.vertices),triangles=len(mesh.loops)-2*len(mesh.polygons),
                sources=['f01134','AW_00-30'],limits='Tip free. Far face, finish and relief estimated.')
