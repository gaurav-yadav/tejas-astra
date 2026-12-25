"""Local shallow relief on the port spine for the exterior art.

Camera angles 0100, 0296 and the LA-5018 photograph support a dark back
edge and taper. Its depth is illustrative. Work on the V29 angular chart.
"""
import bpy,bmesh
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt as split
from warning_step import inside,stats,cross
from cutline import get


def outline(inset):
    # Short curved nose, broad turn at the far end. The lower rear edge
    # stands farther forward on the rolled surface in both side fits.
    t=inset
    z=.0024*t
    hi=[(.173,.2467-z),(.151,.2472-z),(.126,.2493-z),
        (.094,.2526-z),(.061,.258-z),(.031,.265-z),(.007,.272-z),
        (-.011,.278-z),(-.022,.280-z),(-.029,.280-z),
        (-.032+.003*t,.278-z),(-.034+.004*t,.273)]
    rear=[(-.048+.004*t,.215),(-.048+.004*t,.208+.002*t),
          (-.045+.003*t,.205+z),(-.04,.204+z),(-.024,.206+z)]
    lo=[(-.004,.210+z),(.017,.215+z),(.044,.222+z),(.07,.229+z),
        (.108,.235+z),(.148,.238+z),(.173,.2393+z)]
    # Close the nose within the light edge instead of leaving a flat cap.
    end=[(.175-.0015*t,.240+z),(.1765-.0027*t,.242),
         (.1765-.0027*t,.244),(.175-.0015*t,.246-z)]
    return hi+rear+lo+end


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    ob=get('Spine')
    mesh=ob.data
    assert len(mesh.vertices)==1240 and len(mesh.materials)==1
    assert mesh.users==1 and not ob.modifiers and mesh.has_custom_normals
    assert list(mesh.uv_layers.keys())==['UV_Base','UV_Fuselage','UV_Deck','UV_V29Spine']
    before=stats(mesh)
    # Keep all source triangle constraints so only the recessed interior
    # can move. Interpolate the UV layers and corner directions separately.
    selected=[40*i+j for i in (10,11,12)for j in range(4,8)]
    lookup={x:i for i,x in enumerate(selected)}
    faces={p.index for p in mesh.polygons if set(p.vertices)<=set(lookup)}
    assert len(faces)==6 and mesh.vertices[selected[6]].co.y>0
    pts=[mesh.vertices[k].co.copy()for k in selected]
    chart=[V((p.x,.05*(10-k%40)))for k,p in zip(selected,pts)]
    uvs={l.name:[v.uv.copy()for v in l.data] for l in mesh.uv_layers}
    cn=[n.vector.copy()for n in mesh.corner_normals]
    mesh.calc_loop_triangles()
    triangles=[];edges=set()
    for tri in mesh.loop_triangles:
        if tri.polygon_index not in faces:continue
        ids=tuple(lookup[k] for k in tri.vertices)
        triangles.append((ids,tuple(tri.loops)))
        for j in range(3):edges.add(tuple(sorted((ids[j],ids[(j+1)%3]))))
    assert len(triangles)==12
    direct=chart[:];lines=sorted(edges)
    outer,inner=outline(0.),outline(1.)
    for ring in (outer,inner):
        start=len(direct)
        direct.extend(map(V,ring))
        lines.extend((start+i,start+(i+1)%len(ring))for i in range(len(ring)))
    verts,_,regions,orig,_,_=split(direct,lines,[],0,1.e-7,True)
    def bary(p,ids):
        a,b,c=(chart[i]for i in ids)
        r,s=b-a,c-a
        area=cross(r,s)
        u,v=cross(p-a,s)/area,cross(r,p-a)/area
        return 1.-u-v,u,v
    def interp(values,ids,w):
        a,b,c=(values[i] for i in ids)
        return a*w[0]+b*w[1]+c*w[2]
    def source(p):
        for ids,loops in triangles:
            if min(bary(p,ids))>-1.e-6:return ids,loops
        raise ValueError('Outside selected patch')
    def distance(p,ring):
        def to(a,b):
            t=b-a
            return (p-(a+t*max(0.,min(1.,t.dot(p-a)/t.dot(t))))).length
        return min(to(V(a),V(b))for a,b in zip(ring,ring[1:]+ring[:1]))
    def level(p):
        outer_gap=distance(p,outer)
        if outer_gap<1.e-6 or not inside(p,outer):return .0
        inner_gap=distance(p,inner)
        if inner_gap<1.e-6 or inside(p,inner):return 1.
        return outer_gap/(inner_gap+outer_gap)

    bm=bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    original=[bm.verts[j]for j in selected]
    fixed={}
    for f in bm.faces:
        for j,loop in enumerate(f.loops):
            i=mesh.polygons[f.index].loop_start+j
            assert mesh.loops[i].vertex_index==loop.vert.index
            fixed[f,loop.vert]=cn[i]
    for f in [bm.faces[j] for j in faces]:bm.faces.remove(f)
    layers={k:bm.loops.layers.uv[k]for k in uvs}
    mask=bm.verts.layers.float['TJ_BrakeOverlap']
    assert all(abs(p[mask]-1.)<1.e-6 for p in original)
    mesh.materials.append(bpy.data.materials['M_TJ_V6_Scoop_Inside'])
    nodes={};new={};areas={'skin':0,'rim':0,'slope':0}
    depth=.0182
    for tri in regions:
        assert len(tri)==3
        mid=sum((verts[i]for i in tri),V((0.,0.)))/3
        ids,loops=source(mid)
        a,b,c=(verts[i]for i in tri)
        if cross(b-a,c-a)<0:tri=tri[::-1]
        zone='slope' if inside(mid,inner) else ('rim' if inside(mid,outer)else 'skin')
        areas[zone]+=1
        info=[]
        for key in tri:
            p=verts[key]
            w=bary(p,ids)
            assert min(w)>-8.e-5
            q=interp(pts,ids,w)
            n=interp(cn,loops,w).normalized()
            fall=max(.0,min(1.,(.176-p.x)/.224))
            q-=n*(level(p)*(.00032+depth*fall**1.45))
            if key not in nodes:
                old=[j for j in orig[key]if j<len(selected)]
                vertex=original[old[0]]if old else bm.verts.new(q)
                assert len(old)<=1 and (vertex.co-q).length<.000003
                vertex[mask]=1.
                nodes[key]=vertex
            assert (nodes[key].co-q).length<.000003
            if zone=='slope':
                n.x-=.111*fall**.48
                n.normalize()
            info.append((n,w))
        f=bm.faces.new([nodes[i]for i in tri])
        f.smooth=zone!='rim'
        f.material_index=int(zone=='rim')
        f.normal_update()
        for loop,(n,w) in zip(f.loops,info,strict=True):
            new[f,loop.vert]=n if f.smooth else f.normal.copy()
            for name,layer in layers.items():
                loop[layer].uv=interp(uvs[name],loops,w)
    for edge in list(bm.edges):
        if not edge.link_faces and all(v in original for v in edge.verts):
            bm.edges.remove(edge)
    assert all(v.is_valid and v.link_faces for v in original)
    bm.normal_update()
    order=[new[(f,l.vert)] if (f,l.vert)in new else fixed[(f,l.vert)]
           for f in bm.faces for l in f.loops]
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    assert not mesh.validate()
    assert len(order)==len(mesh.loops)
    mesh.normals_split_custom_set(order)
    after=stats(mesh)
    assert all(areas.values()) and before['open_edges']==after['open_edges']==0
    assert after['area']>1.e-10 and not after['zero_edges']
    return dict(before=before,after=after,port=areas,old_faces=sorted(faces),
                rim=outer,slope=inner,art_depth=depth)
