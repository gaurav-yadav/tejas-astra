"""V54 · Narrow the long field on the underside to follow the short plates.

All dimensions are local art coordinates. The ratios are estimated from
f20532 and f20535. Inner faces, folded clearance and the animation pivot
are visual choices on the existing scene. Never use this for engineering.
"""
import bpy
from mathutils import Matrix, Vector
from cutline import get,clamp
from chin_coat import ROW,BOUNDS

EDGE=.218
LIFT=-.0233


def rise(x,y):
    # Match the shallow slope under the nose. This is a local fit to
    # the original V13 vertices, including their small outward roll.
    t=clamp((x-2.9286)/1.2224)
    return ((.756+.089*t)+(.684+.268*t)*y*y)*y*y


def reshape(p,y):
    p.z+=rise(p.x,y)-rise(p.x,abs(p.y))
    p.y=y if p.y>0 else -y


def opening():
    import bmesh
    # Preserve the old corner flow and UVs. Join a narrow band of new
    # skin to the existing boundary with shared points on all three
    # sides. No plate floats on top of the bay. Extend the old UVs
    # across the new band using the adjoining uncut face as a guide.
    body=get('Body').data
    assert len(body.vertices)==2643 and body.has_custom_normals
    bm=bmesh.new()
    bm.from_mesh(body)
    bm.verts.ensure_lookup_table()
    verts=list(bm.verts)
    normals={}
    for f in bm.faces:
        for i,l in enumerate(f.loops):
            j=body.polygons[f.index].loop_start+i
            assert l.vert.index==body.loops[j].vertex_index
            normals[f,l.vert]=body.corner_normals[j].vector.copy()
    updated=set()
    corners={}
    for sd,sign,indices,back,front in (
        ('L',1,[1731,1729,1728,1727,1726,1725,1724,1732],(1703,1699),(1704,1705)),
        ('R',-1,[1721,1719,1718,1717,1716,1715,1714,1722],(1702,1700),(1709,1708))):
        row=[verts[i] for i in indices]
        assert all(abs(v.co.y-sign*.276)<.00001 for v in row)
        assert all(v.co.x<w.co.x for v,w in zip(row,row[1:]))
        def branch(pair):
            a,b=(verts[i] for i in pair)
            assert sign*a.co.y<EDGE<sign*b.co.y and a.co.y*sign>0
            edge=bm.edges.get((a,b))
            assert edge.is_boundary
            _,v=bmesh.utils.edge_split(edge,a,(sign*EDGE-a.co.y)/(b.co.y-a.co.y))
            return v
        left=branch(back)
        right=branch(front)
        new=[left]
        for q in row[1:-1]:
            p=q.co.copy()
            reshape(p,EDGE)
            new.append(bm.verts.new(p))
        new.append(right)
        updated.update([*row,*new,verts[back[1]],verts[front[1]]])
        for j,(a,b) in enumerate(zip(row,row[1:])):
            outside=bm.edges.get((a,b))
            assert outside.is_boundary
            ob=outside.link_faces[0]
            span=[new[j],a,b,new[j+1]]
            if j==0:span.insert(1,verts[back[1]])
            if j==len(row)-2:span.insert(-1,verts[front[1]])
            face=bm.faces.new(span if sign==1 else span[::-1])
            face.material_index=0
            face.smooth=True
            for end in (a,b):
                mate=min((v for v in ob.verts if v not in (a,b)),key=lambda v:abs(v.co.x-end.co.x))
                assert abs(mate.co.x-end.co.x)<.00001
                l,r=(next(u for u in ob.loops if u.vert==v) for v in (end,mate))
                for q in face.loops:
                    if abs(q.vert.co.x-end.co.x)>.00001:continue
                    w=(q.vert.co.y-end.co.y)/(mate.co.y-end.co.y)
                    for layer in bm.loops.layers.uv.values():
                        q[layer].uv=l[layer].uv+w*(r[layer].uv-l[layer].uv)
        corners[sd]=[list(v.co) for v in new]
    assert all(e.is_boundary or e.is_contiguous for e in bm.edges)
    bm.normal_update()
    order=[]
    for f in bm.faces:
        for l in f.loops:
            v=l.vert
            if v in updated:
                x,y,z=v.co
                t=clamp((x-2.9286)/1.2224)
                slope=(1.512+.178*t+4*(.684+.268*t)*y*y)*y
                n=Vector((.029+.074*y*y,slope,-1.)).normalized()
            else:n=normals[f,v]
            order.append(n)
    bm.to_mesh(body)
    bm.free()
    body.update()
    assert len(order)==len(body.loops) and not body.validate()
    body.normals_split_custom_set(order)
    return corners


def liner():
    well=get('FrontWell').data
    def narrow(p):
        # The small step immediately behind the field stays on the old
        # inner rim. The far end of the opening tapers into the blade.
        if p.x<2.92699:return
        y=abs(p.y)
        if y<.11301:return
        u=.113+(y-.113)*(EDGE-.113)/(.276-.113)
        h=p.z
        reshape(p,u)
        if h>1.91:p.z=h
    for v in well.vertices:narrow(v.co)
    well.update()
    for name in ('FrontWellLip','FrontWellBorder','FrontWellBack'):
        d=get(name).data
        for sp in d.splines:
            for pt in sp.points:
                p=pt.co.xyz.copy()
                narrow(p)
                pt.co.xyz=p


def trim(side):
    sign=1 if side=='L' else -1
    leaf=get('FrontLeaf_'+side)
    inset=get('FrontLeafInset_'+side)
    roll=get('FrontLeafEdge_'+side)
    ctrl=leaf.parent
    assert ctrl.name=='CTRL_TJ_FrontLeaf_'+side and len(ctrl.children)==3
    assert abs(ctrl.matrix_world.to_translation().y-sign*.276)<.0001
    delta=Vector((0.,sign*(EDGE-.276),LIFT))
    before={ob:ob.matrix_world.copy() for ob in ctrl.children}
    ctrl.matrix_parent_inverse=Matrix.Translation(delta)@ctrl.matrix_parent_inverse
    for ob in ctrl.children:
        ob.matrix_parent_inverse=Matrix.Translation(-delta)@ob.matrix_parent_inverse
    bpy.context.view_layer.update()
    for ob,mat in before.items():
        assert max(abs(a-b) for r,q in zip(mat,ob.matrix_world) for a,b in zip(r,q))<1.e-6

    # Keep the underlying field clear of the old painted surround. The
    # exposed lip now comes from the opening itself. Preserve the two
    # separate small dark marks by sampling the old paint through .187.
    mesh=leaf.data
    assert len(mesh.vertices)==690
    half=EDGE-(.0071 if side=='L' else .0018)
    for i,v in enumerate(mesh.vertices):
        p=v.co
        y=abs(p.y)
        u=(y-.00012)/(.27543-.00012)
        ny=.00012+u*(half-.00012)
        if i>=345:
            ny=min(ny,half-.0054)
        reshape(p,ny)
    mesh.update()
    layer=mesh.uv_layers['UV_V13Chin']
    for loop in mesh.loops:
        y=abs(mesh.vertices[loop.vertex_index].co.y)
        v=y-max(0.,y-.183)*.48
        layer.data[loop.index].uv.y=1-(v+(ROW if sign<0 else 0)-BOUNDS[1])/BOUNDS[3]
    leaf.modifiers['Rolled highlight'].width=.0004
    def inside(p):
        reshape(p,.038+(abs(p.y)-.038)*(half-.073)/.20)
    for v in inset.data.vertices:inside(v.co)
    inset.data.update()
    # Keep the existing inset. Nest the bead into it so the turned
    # edge clears the outside of the twin wheels during the fold.
    roll.data.bevel_depth=.00226
    for sp in roll.data.splines:
        for pt in sp.points:
            p=pt.co.xyz.copy()
            inside(p)
            p.z-=.00112
            pt.co.xyz=p
    return dict(half=half,delta=list(delta))


def pale():
    mat=get('V1_ChinPair').data.materials[0]
    assert mat.name=='M_TJ_V1_ChinPale' and mat.users==1
    b=mat.node_tree.nodes['Principled BSDF'].inputs
    b['Base Color'].default_value=mat.diffuse_color=(.964,.961,.904,1)
    b['Roughness'].default_value=mat.roughness=.494
    b['Metallic'].default_value=mat.metallic=.016


def apply():
    s=bpy.context.scene
    assert bpy.app.background and s.frame_current==1
    changes=opening()
    liner()
    sides={sd:trim(sd) for sd in 'LR'}
    pale()
    return dict(body=changes,sides=sides,edge=EDGE,source=['f20532','f20535'],
                limits='Projected width, light and dark edges. Inner finish provisional.')
