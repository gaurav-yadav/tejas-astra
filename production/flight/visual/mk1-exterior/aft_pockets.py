"""Shallow paired tapers in the lower body for the 14:16 roll.

Each stays within a single existing quad. Split along the original diagonal
to preserve the existing body, corner normal and UV interpolation outside
the small return. The form and its depth are visual estimates.
"""
from math import atan2
import bpy,bmesh
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
from warning_step import inside,stats,cross
from cutline import get


def xy(p):
    return V((p.x,.65*atan2(abs(p.y),2.02-p.z)))


def outline(t):
    # A short almost upright rear edge with a faintly scooped forward end.
    perimeter=[(-4.098,.701),(-4.091,.700),(-4.080,.702),
               (-4.057,.711),(-4.034,.718),(-4.012,.723),
               (-3.986,.727),(-3.978,.729),(-3.976,.731),
               (-3.977,.734),(-3.981,.735),(-4.007,.739),
               (-4.026,.742),(-4.051,.749),(-4.078,.759),
               (-4.090,.763),(-4.096,.763),(-4.099,.761),
               (-4.100,.756),(-4.101,.720),(-4.101,.707)]
    return [(-4.04+(x+4.04)*(.925-t*.031),.732+(v-.732)*(.969-t*.059))
            for x,v in perimeter]


def patch(bm,m,index,sign,rim,base,uvsets,cn,normals):
    f=m.polygons[index]
    ids=list(f.vertices)
    assert len(ids)==4 and f.material_index==0 and f.use_smooth
    pts=[m.vertices[i].co.copy() for i in ids]
    assert all(p.y*sign>0 and -4.111<p.x<-3.739 for p in pts)
    chart=[xy(p) for p in pts]
    tris=[]
    edges=set()
    for tri in m.loop_triangles:
        if tri.polygon_index!=index:continue
        slots=[ids.index(k)for k in tri.vertices]
        tris.append((slots,list(tri.loops)))
        edges.update(tuple(sorted((slots[k-1],slots[k])))for k in range(3))
    assert len(tris)==2 and len(edges)==5
    lines=sorted(edges)
    outer,inner=outline(0.),outline(1.)
    table=chart[:]
    for loop in (outer,inner):
        start=len(table)
        table.extend(map(V,loop))
        lines.extend((start+i,start+(i+1)%len(loop))for i in range(len(loop)))
    coords,_,regions,src,_,_=delaunay_2d_cdt(table,lines,[],0,1.e-7,True)

    def weights(p,sub):
        a,b,c=[chart[k] for k in sub]
        u,v=b-a,c-a
        area=cross(u,v)
        x,y=cross(p-a,v)/area,cross(u,p-a)/area
        return (1.-x-y,x,y)

    def interp(data,keys,w):
        return data[keys[0]]*w[0]+data[keys[1]]*w[1]+data[keys[2]]*w[2]

    def dist(p,loop):
        def gap(a,b):
            d=b-a
            return (p-a-d*max(.0,min(1.,(p-a).dot(d)/d.length_squared))).length
        return min(gap(V(loop[i-1]),V(loop[i]))for i in range(len(loop)))

    def ramp(p):
        if dist(p,outer)<1.e-6 or not inside(p,outer):return .0
        if dist(p,inner)<1.e-6 or inside(p,inner):return 1.
        return dist(p,outer)/(dist(p,inner)+dist(p,outer))

    vlayer=bm.verts.layers.float['TJ_BrakeOverlap']
    bm.verts.ensure_lookup_table()
    original=[bm.verts[i] for i in ids]
    assert all(abs(v[vlayer])<1.e-7 for v in original)
    uv={name:bm.loops.layers.uv[name] for name in uvsets}
    nodes={}
    areas=dict(skin=0,wall=0,slope=0)
    for tri in regions:
        assert len(tri)==3
        a,b,c=[coords[i] for i in tri]
        mid=(a+b+c)/3.
        if sign*cross(b-a,c-a)>0:tri=tri[::-1]
        i,j=next((i,j)for i,j in tris if min(weights(mid,i))>-1.e-6)
        zone='slope' if inside(mid,inner) else ('wall' if inside(mid,outer)else 'skin')
        areas[zone]+=1
        values=[]
        for k in tri:
            p=coords[k]
            w=weights(p,i)
            assert min(w)>-.00004
            normal=interp(cn,j,w).normalized()
            fall=min(1.,max(.0,(-p.x-3.976)/.125))
            q=interp(pts,i,w)-normal*ramp(p)*(.00024+.0083*fall**1.36)
            if k not in nodes:
                retained=[v for v in src[k]if v<4]
                nodes[k]=original[retained[0]] if retained else bm.verts.new(q)
                nodes[k][vlayer]=0.
            assert (nodes[k].co-q).length<.000003
            if zone=='slope':
                normal.x-=.099*fall**.36
                normal.normalize()
            values.append((normal,w))
        face=bm.faces.new([nodes[k] for k in tri])
        face.material_index={'skin':0,'slope':base,'wall':rim}[zone]
        face.smooth=zone!='wall'
        face.normal_update()
        for corner,(n,w)in zip(face.loops,values,strict=True):
            normals[face,corner.vert]=n if face.smooth else face.normal.copy()
            for label,layer in uv.items():
                corner[layer].uv=interp(uvsets[label],j,w)
    assert min(areas.values())>0
    return areas


def apply():
    m=get('Body').data
    assert bpy.app.background and m.users==1 and m.has_custom_normals
    assert len(m.vertices)==1991 and len(m.polygons)==1880 and len(m.materials)==5
    before=stats(m)
    coords={layer.name:[j.uv.copy()for j in layer.data] for layer in m.uv_layers}
    cn=[j.vector.copy()for j in m.corner_normals]
    m.calc_loop_triangles()
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    selected={1345:1,1332:-1}
    normals={}
    for f in bm.faces:
        if f.index in selected:continue
        for j,loop in enumerate(f.loops):
            i=m.polygons[f.index].loop_start+j
            assert m.loops[i].vertex_index==loop.vert.index
            normals[f,loop.vert]=cn[i]
    for face in [bm.faces[i]for i in selected]:bm.faces.remove(face)
    for name in ('M_TJ_V6_Scoop_Inside','M_TJ_V1_LowerLiner'):
        m.materials.append(bpy.data.materials[name])
    counts={str(i):patch(bm,m,i,s,5,6,coords,cn,normals) for i,s in selected.items()}
    bm.normal_update()
    output=[normals[f,l.vert] for f in bm.faces for l in f.loops]
    bm.to_mesh(m)
    bm.free()
    m.update()
    assert len(output)==len(m.loops) and not m.validate()
    m.normals_split_custom_set(output)
    after=stats(m)
    assert not after['zero_edges'] and after['area']>1.e-10
    assert before['open_edges']==after['open_edges']
    return dict(before=before,after=after,counts=counts)
