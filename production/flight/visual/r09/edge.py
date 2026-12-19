"""Narrow stationary recess under the rear perimeter. Follows the two evaluated
silhouettes at the central pose. The airframe and control keep their old separation.
"""
from mathutils import Vector as V
import bpy,bmesh

def reveal(s,fin,back,prototype,xform):
    def pts(o):
        T=xform(o)
        return [T@v.co for v in o.data.vertices]
    a,b=pts(fin),pts(back)
    assert len(a)==70 and len(b)==16
    # Pair the two edges in profile, walking from bottom aft through the two
    # front corners to top aft. Taper the small relief at the bottom corner.
    # The outside rail is buried in the existing stationary face.
    outer=[(57,.001,-.002),(54,.002,-.002),(56,.0025,0),(61,.002,.002),(58,0,.002),(59,.001,.002)]
    inner=[(3,.001,-.014),(0,.0074,-.0065),(2,.0035,0),(7,.0032,.007),(4,0,.007),(5,.001,.007)]
    pts3=[];faces=[]
    for u,v in zip(outer,inner):
        l,h=(a[u[0]],b[v[0]])
        q=V((l.x+u[1],0,l.z+u[2]))
        r=V((h.x+v[1],0,h.z+v[2]))
        # Recess the outer wall just under the fixed paint, then taper into
        # the dark centre. A vertical sheet here left an overly black line.
        width=max(.005,abs(l.y)-.0025)
        pts3.extend((q+V((0,width,0)),r+V((0,.0022,0)),r-V((0,.0022,0)),q-V((0,width,0))))
    n=len(pts3)
    for i in range(0,n-4,4):
        for j in range(4):
            k=(j+1)%4
            faces.append((i+j,i+k,i+k+4,i+j+4))
    faces.extend([(3,2,1,0),tuple(range(n-4,n))])
    name='SM_TJ_FinInnerEdge'
    assert name not in s.objects
    m=bpy.data.meshes.new(name)
    m.from_pydata(pts3,[],faces)
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0
    bm.to_mesh(m);bm.free()
    assert not m.validate()
    m.update()
    uv=m.uv_layers.new(name='UV_Base')
    # Give each face its own strip of UV space. The return is solid matte paint.
    for i,f in enumerate(m.polygons):
        for index,(du,dv) in zip(f.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):
            uv.data[index].uv=((i%4+.05+du*.9)/4.,(i//4+.05+dv*.9)/6.)
    paint=prototype.copy();paint.name='M_TJ_V09_InnerEdge'
    paint.diffuse_color=(.156,.196,.229,1)
    bs=paint.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=paint.diffuse_color
    bs.inputs['Roughness'].default_value=.73
    m.materials.append(paint)
    o=bpy.data.objects.new(name,m)
    fin.users_collection[0].objects.link(o)
    o.parent=s.objects['TJ • Root']
    o['Role']='Visual backing inside the fin edge. Fixed. No change to poses.'
    return dict(name=name,triangles=sum(len(f.vertices)-2 for f in m.polygons),frame=s.frame_current)
