"""V42 · shallow red shoulder detail and two small light-catching marks.

0053, 0098, f02364, 0290 and 0291 show a red circle with a darker centre
on the left side only. An adjoining mark amongst the red rays changes
contrast between V08 and 0290. Depth and centre shapes are estimates.
"""
from math import tau,cos,sin
import bpy,bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from cutline import get
from weather import grain

RECESS,OXIDE,RED,LIP,SHADOW,GREY,PALE=range(7)


def finishes():
    def paint(name,rgb,metal,rough):
        tag='M_TJ_V42_'+name
        assert tag not in bpy.data.materials
        m=bpy.data.materials.new(tag)
        m.use_nodes=True
        m.diffuse_color=(*rgb,1.)
        m.roughness=rough
        m.metallic=metal
        bs=m.node_tree.nodes['Principled BSDF'].inputs
        bs['Base Color'].default_value=m.diffuse_color
        bs['Roughness'].default_value=rough
        bs['Metallic'].default_value=metal
        if name in ('Crimson','Edge','Wine'):grain(m,.151,.047,275.,.000073)
        return m
    return [paint('Seam',(.023,.030,.037),.17,.534),
            paint('Wine',(.199,.012,.023),.129,.571),
            paint('Crimson',(.364,.014,.036),.098,.619),
            paint('Edge',(.387,.021,.046),.201,.467),
            paint('Dark',(.064,.017,.026),.34,.486),
            paint('Pewter',(.083,.096,.119),.531,.46),
            paint('Light',(.306,.335,.346),.601,.353)]


def press(name,tree,mat,side,x,z,rx,rz,segments,shape,small=False):
    sign=1 if side=='L' else -1
    vertices=[]
    rings=[]
    faces=[]
    slots=[]
    charts=[]
    def point(a,r):
        p=cos(a)
        q=sin(a)
        return x+rx*r*(p-(.153 if small else .0)*q),z+rz*r*q
    def sample(x,z,h):
        hit=tree.ray_cast((x,1.7*sign,z),(0.,-sign,0.),1.4)[0]
        assert hit is not None and hit.y*sign>.399
        vertices.append((hit.x,hit.y+h*sign,hit.z))
        return len(vertices)-1
    def polygon(indices,slot,chart):
        faces.append(indices)
        slots.append(slot)
        charts.append(chart)
    for j,(r,h,slot) in enumerate(shape):
        ring=[]
        for i in range(segments):
            a=tau*i/segments
            u,v=point(a,r)
            # A slight taper at the catch inside the red centre.
            if not small and r<.32:
                # The pale point is a short off-centre glint in the image.
                # Keep a narrow flat set within a much darker hollow.
                amt=min(1.,max(0.,(.28-r)/.16))
                c=cos(a)
                d=sin(a)
                u+=rx*(.024+amt*(.065-r*(.57*c-.185*d)))
                v-=rz*(.018+amt*(.042+r*(.146*d+.126*c)))
                h1=h+amt*r*.0025*(d-c)
            else:h1=h
            ring.append(sample(u,v,h1))
        if j:
            prev=rings[-1]
            for i in range(segments):
                polygon([prev[i-1],prev[i],ring[i],ring[i-1]],slot,0 if j<2 else 1)
        rings.append(ring)
    # Close the back through an intermediate ring under the skin.
    rear=[sample(*point(tau*i/segments,.58),shape[0][1]-.001)for i in range(segments)]
    back=sample(x,z,shape[0][1]-.001)
    front=sample(x+rx*(.089 if not small else 0.),z-rz*(.06 if not small else 0.),shape[-1][1])
    for i in range(segments):
        polygon([rings[0][i],rings[0][i-1],rear[i-1],rear[i]],RECESS,0)
        polygon([rear[i],rear[i-1],back],RECESS,0)
        polygon([rings[-1][i-1],rings[-1][i],front],shape[-1][-1],1)
    key='SM_TJ_V42_'+name
    assert key not in bpy.data.objects
    mesh=bpy.data.meshes.new('TJ • V42 '+name)
    mesh.from_pydata(vertices,[],faces)
    refs=sorted(set(slots))
    for i in refs:mesh.materials.append(mat[i])
    bm=bmesh.new()
    bm.from_mesh(mesh)
    for f,slot in zip(bm.faces,slots,strict=True):
        f.material_index=refs.index(slot)
        f.smooth=True
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert not mesh.validate()
    uv=mesh.uv_layers.new(name='UV_Base')
    for f,half in zip(mesh.polygons,charts,strict=True):
        for n in f.loop_indices:
            j=mesh.loops[n].vertex_index
            p,_,q=mesh.vertices[j].co
            # Put the rear and outer wall on their own island. Separate
            # concentric UVs keep all near-vertical return faces editable.
            if j<len(shape)*segments:
                row,i=divmod(j,segments)
                r=(.89+.088*row) if half==0 else 1.-.87*(row-1)/(len(shape)-2)
                a=tau*i/segments
                u,v=r*cos(a),r*sin(a)
            else:
                v=(q-z)/rz
                u=(p-x)/rx+(.153 if small else .0)*v
            uv.data[n].uv=(.25+.5*half+.233*u,.5+.233*v)
    mesh.calc_loop_triangles()
    assert all(abs((uv.data[j].uv-uv.data[i].uv).cross(uv.data[k].uv-uv.data[i].uv))>1.e-8
               for t in mesh.loop_triangles for i,j,k in [t.loops])
    ob=bpy.data.objects.new(key,mesh)
    get('V1_Shoulder_R').users_collection[0].objects.link(ob)
    ob.parent=get('Body').parent
    assert ob.matrix_parent_inverse.is_identity and ob.matrix_basis.is_identity
    return dict(name=key,triangles=len(mesh.loop_triangles),rings=len(shape),segments=segments)


def apply():
    assert bpy.app.background
    body=get('Body')
    tree=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
    mat=finishes()
    a=press('PortCircle',tree,mat,'L',1.758,2.312,.0465,.043,40,[
        (.969,-.0041,RECESS),(1.,.00068,RECESS),(.980,.00189,OXIDE),
        (.945,.00263,LIP),(.869,.0030,RED),(.707,.00322,RED),
        (.435,.00331,RED),(.388,.00362,RED),(.345,.00351,OXIDE),
        (.315,.00295,OXIDE),(.244,.00126,SHADOW),(.171,.00098,SHADOW),
        (.14,.00124,OXIDE),(.116,.00144,GREY),(.089,.00169,PALE)])
    b=[press('Fleck_'+side,tree,mat,side,2.183,2.305,.00635,.00465,14,[
        (.948,-.0016,RECESS),(1.,.00061,RECESS),(.83,.00123,GREY),
        (.64,.00307,GREY),(.38,.00434,PALE)],True)for side in 'LR']
    return dict(left=a,tips=b,finishes=[m.name for m in mat])
