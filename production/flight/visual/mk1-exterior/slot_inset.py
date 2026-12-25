"""V64 · Sink the four existing dark strokes into the fixed centre skin.

Keep the V12 stations. End curves and the small return are visual estimates
from f20533, f20535 and f17478. No real-world depth is implied.
"""
from math import pi,cos,sin
import bmesh,bpy
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
from cutline import get
from wing_satin import replace
from shoulder_grille import gap,interp
from warning_step import cross,inside,stats

STATIONS=(-1.439,-1.3576,-1.2762,-1.1954)


def arc(x,r):
    return [V((x+r*cos(a),s*.1215+r*sin(a))) for s in (1,-1)
            for a in [pi*(i/8.+(s<0)) for i in range(9)]]


def surface(m):
    # Constrain the cuts to the original diagonals of the 16 quads.
    # Include all three UV maps on each side of the new bevel.
    columns=[9,10,11]
    keys=[13*i+j for i in columns for j in range(2,11)]
    xyz=[m.vertices[j].co.copy() for j in keys]
    xy=[p.xy for p in xyz]
    source=[];edges=set();removed=set()
    m.calc_loop_triangles()
    for tri in m.loop_triangles:
        if not all(i in keys for i in tri.vertices):continue
        removed.add(tri.polygon_index)
        ids=[keys.index(i) for i in tri.vertices]
        source.append((ids,list(tri.loops)))
        edges.update(tuple(sorted((ids[i-1],ids[i]))) for i in range(3))
    assert len(removed)==16 and len(source)==32
    assert all(m.polygons[i].material_index==0 for i in removed)
    outlines=[[arc(x,r) for r in (.0124,.0111,.0094)] for x in STATIONS]
    for group in outlines:
        for row in group:
            start=len(xy)
            xy+=row
            edges.update((start+i,start+(i+1)%len(row)) for i in range(len(row)))
    pos,_,tris,orig,_,_=delaunay_2d_cdt(xy,sorted(edges),[],0,2.e-7,True)
    def local(p):
        return outlines[min(range(4),key=lambda i:abs(p.x-STATIONS[i]))]
    def lower(p):
        # The skin is thin along the centre crease. Make both ends
        # slightly deeper where the full section returns.
        for i,r in enumerate(local(p)):
            if gap(p,r)<1.5e-6:
                return (0.,.00021,.00057+.00201*min(1.,max(0.,(abs(p.y)-.045)/.053)))[i]
        assert not inside(p,local(p)[0])
        return 0.
    def weight(p,ids):
        a,b,c=[xy[i]for i in ids]
        d=cross(b-a,c-a)
        u,v=cross(p-a,c-a)/d,cross(b-a,p-a)/d
        return (1.-u-v,u,v)
    tex={u.name:[p.uv.copy()for p in u.data]for u in m.uv_layers}
    assert len(tex)==3
    old=[n.vector.copy()for n in m.corner_normals]
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table()
    uv={u:bm.loops.layers.uv[u] for u in tex}
    normal={}
    original=[bm.verts[i] for i in keys]
    for f in list(bm.faces):
        if f.index in removed:
            bm.faces.remove(f)
            continue
        for n,l in enumerate(f.loops):
            normal[f,l.vert]=old[m.polygons[f.index].loop_start+n]
    for e in list(bm.edges):
        if not e.link_faces:bm.edges.remove(e)
    table={};count=[0]*4;walls=[]
    for tri in tris:
        # The convex hull can include thin triangles across the two
        # nearly collinear long outer borders. The host ends at those edges.
        boundary={k for i in tri for k in orig[i] if k<len(keys)}
        if boundary in ({0,9,18},{8,17,26}):continue
        a,b,c=(pos[i]for i in tri)
        p=(a+b+c)/3
        hits=[(ids,loops) for ids,loops in source if min(weight(p,ids))>-.000003]
        if not hits:continue
        ids,loops=hits[0]
        if cross(b-a,c-a)>0:tri=tri[::-1]
        band=sum(inside(p,row)for row in local(p))
        count[band]+=1
        weights=[]
        for j in tri:
            pt=pos[j]
            w=weight(pt,ids)
            assert min(w)>-.00004
            weights.append(w)
            if j in table:continue
            q=interp(xyz,ids,w)
            q.z+=lower(pt)
            existing=[k for k in orig[j] if k<len(keys)]
            if existing:
                v=original[existing[0]]
                assert (v.co-q).length<3.e-6
            else:v=bm.verts.new(q)
            table[j]=v
        f=bm.faces.new([table[j] for j in tri])
        f.material_index=(0,0,2,3)[band]
        f.smooth=True
        if band in (1,2):walls.append(f)
        for l,w in zip(f.loops,weights):
            for name,u in uv.items():l[u].uv=interp(tex[name],loops,w)
            normal[f,l.vert]=interp(old,loops,w).normalized()
    bm.normal_update()
    for f in walls:
        for l in f.loops:
            key=f,l.vert
            normal[key]=normal[key].lerp(f.normal,.84).normalized()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    custom=[normal[f,l.vert] for f in bm.faces for l in f.loops]
    bm.to_mesh(m)
    bm.free()
    m.update()
    assert not m.validate() and len(custom)==len(m.loops)
    m.normals_split_custom_set(custom)
    return count


def apply():
    assert bpy.app.background
    skin=get('V1_CentreSkin').data
    marks=get('V1_LowerSlots').data
    assert not skin.has_custom_normals and len(skin.materials)==2
    assert len(skin.vertices)==520 and len(marks.vertices)==423
    assert skin.users==marks.users==1
    before=[stats(mesh) for mesh in [skin,marks]]
    for i,name in enumerate(('ApertureRim','Aperture')):
        mat=marks.materials[i]
        assert mat.name=='M_TJ_V12_'+name
        if i==1:
            # A matte, dark floor keeps the art readable in direct sun.
            # The neighbouring split rectangle keeps the V12 material.
            mat=mat.copy()
            mat.name='M_TJ_V64_Inset'
            mat.diffuse_color=(.0016,.0023,.0037,1.)
            sockets=mat.node_tree.nodes['Principled BSDF'].inputs
            sockets['Base Color'].default_value=mat.diffuse_color
            sockets['Specular IOR Level'].default_value=.097
        skin.materials.append(mat)
    bands=surface(skin)
    # Remove only the two overlaid islands for each of the four strokes.
    bm=bmesh.new()
    bm.from_mesh(marks)
    select=[v for v in bm.verts if v.index<200]
    assert all(abs(v.co.x-STATIONS[v.index//50])<.012 and abs(v.co.y)<.135
               for v in select)
    bmesh.ops.delete(bm,geom=select,context='VERTS')
    bm.to_mesh(marks)
    bm.free()
    marks.update()
    assert len(marks.vertices)==223 and not marks.validate()
    after=[stats(mesh) for mesh in [skin,marks]]
    assert not after[0]['open_edges'] and not after[0]['zero_edges']
    assert after[0]['area']>1.e-11 and not after[1]['zero_edges']
    film=replace('TJ • V38 • Satin','V38-satin.png','V64-web.png',['V1_CentreSkin'])
    return dict(before=before,after=after,bands=bands,stations=STATIONS,film=film)
