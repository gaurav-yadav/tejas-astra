"""V26 • Seat a short, stepped face in each intake warning.

Adapted from the local r46/pass_art.py experiment for the revised V24
shape. The opaque face carries the current UV_V04_Intake paint. The
narrow aft step reads darker on the front quarter. Depth and outline
are visual estimates. No motion or function is implied by the images.
"""
import bpy, bmesh
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt as triangulate
s = bpy.context.scene

def relief(uv,side):
    u,v=uv
    return ((u+1.92)/4 if side=='R'else (2.08-u)/4,(v-1.212)/2+(.5 if side=='R'else 0))
def map_skin(uv,side):
    # The hatch on the original colour, sheen and relief sheets ended
    # before the next vertical seam. Continue the horizontal seam under
    # the old location with a nearby section of the undisturbed skin.
    u,v=uv
    x=4*u-1.92 if side=='R'else 2.08-4*u
    y=2*v+.212 if side=='R'else 2*v+1.212
    def join(t):
        if t<1.01:return 1.738+(1.01-t)*.020/.587
        return 1.738+(t-1.01)*.001/.67
    new=.786+(x-.974)*.792
    assert .742<new<1.003,(x,new)
    return relief((new,y+join(new)-join(x)),side)
aft,front=1.182,1.308
def contour(margin):
    # A narrow step at each end of the darker aft side. Artwork coordinates.
    a,b=aft+margin,front-margin
    h=a+.026
    lo,hi=1.570+margin,1.838-margin
    return [(b,lo),(b,hi),(h,hi),(h,hi-.014),(a,hi-.014),
            (a,lo+.014),(h,lo+.014),(h,lo)]
def inside(p,form):
    x,y=p
    count=0
    for a,b in zip(form,form[1:]+form[:1]):
        if (a[1]>y)!=(b[1]>y):
            count+=int(x<a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]))
    return bool(count%2)
def cross(a,b):return a.x*b.y-b.x*a.y
def stats(m):
    bm=bmesh.new()
    bm.from_mesh(m)
    d=dict(vertices=len(m.vertices),polygons=len(m.polygons),
        zero_edges=sum(e.calc_length()<1.e-7 for e in bm.edges),
        open_edges=sum(not e.is_manifold for e in bm.edges),
        area=min(f.calc_area()for f in bm.faces))
    bm.free()
    return d
def cheek(side,sign,recess,seam):
    o=s.objects['SM_TJ_Cheek_'+side]
    m=o.data
    assert not len(o.modifiers)and not m.has_custom_normals and m.users==1 and len(m.vertices)==822
    assert m.materials[0].name=='M_TJ_Shoulders'and o.parent==s.objects['TJ • Root']
    assert not o.animation_data and not m.shape_keys
    before=stats(m)
    # Work on a single-valued region of the cheek side, keeping the outer
    # boundary vertices. All old triangle edges are constraints, including
    # the UV island divisions in the base unwrap.
    def index(row,j):return row*40+(j if side=='R'else (20-j)%40)
    ids=[index(row,j)for row in range(3,8)for j in range(15,27)]
    old={k:i for i,k in enumerate(ids)}
    selected=[p.index for p in m.polygons if all(j in old for j in p.vertices)]
    assert len(selected)==44
    m.calc_loop_triangles()
    pts=[m.vertices[k].co.copy()for k in ids]
    base=[V((p.x,p.z))for p in pts]
    faces=[];edges=set()
    for t in m.loop_triangles:
        if t.polygon_index not in selected:continue
        vs=tuple(old[k]for k in t.vertices)
        edges.update(tuple(sorted((vs[i],vs[(i+1)%3])))for i in range(3))
        faces.append((vs,tuple(t.loops)))
    assert len(faces)==88
    uv={layer.name:[l.uv.copy()for l in layer.data]for layer in m.uv_layers}
    normals=[c.vector.copy()for c in m.corner_normals]
    # Remove the older rounded hatch from the surrounding skin locally.
    # Reuse an unmarked piece of the same packed sheet for that small area.
    clear=[(.989,1.516),(1.256,1.516),(1.240,1.744),(1.218,1.921),(.989,1.921)]
    outer=contour(0.);inner=contour(seam)
    # A tiny flat return on the shadow side keeps the join visible
    # broadside. The unmodified opaque edge shader is used on the return.
    turn=[(aft,1.584),(aft,1.824),(aft-.0023,1.824),(aft-.0023,1.584)]
    all_points=list(base);lines=sorted(edges)
    for loop in [clear,outer,inner,turn]:
        start=len(all_points);all_points.extend(map(V,loop))
        lines.extend((start+i,start+(i+1)%len(loop)) for i in range(len(loop)))
    out,_,tris,parents,_,_=triangulate(all_points,lines,[],0,1.e-7,True)
    def weights(p,t):
        a,b,c=(base[j]for j in t)
        u,v=b-a,c-a
        denom=cross(u,v)
        s,t=cross(p-a,v)/denom,cross(u,p-a)/denom
        return (1-s-t,s,t)
    def source(p):
        for ids0,loops in faces:
            w=weights(p,ids0)
            if min(w)>-1.e-6:return ids0,loops
        return None
    def interp(arr,indices,w):
        a,b,c=indices
        return arr[a]*w[0]+arr[b]*w[1]+arr[c]*w[2]
    def level(p):
        # Positive towards the inside of the stepped outline.
        x,z=p
        hi,lo=1.838,1.570
        gap=min(z-lo,hi-z,front-x,max(x-(aft+.026),min(x-aft,z-lo-.014,hi-z-.014)))
        return max(0,min(1,gap/seam))
    def depth(p):
        run=(p.x-aft)/(front-aft)
        return recess*(1-run)+.0015*run
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    oldverts=[bm.verts[k]for k in ids]
    # Keep a normal per original loop. Cast the new loop positions into
    # those triangles on the untouched parent before seating the face.
    fixed={}
    for f in bm.faces:
        for j,l in enumerate(f.loops):
            i=m.polygons[f.index].loop_start+j
            assert m.loops[i].vertex_index==l.vert.index
            fixed[f,l.vert]=normals[i]
    for f in [bm.faces[i]for i in selected]:bm.faces.remove(f)
    uvl={k:bm.loops.layers.uv[k]for k in uv}
    m.materials.append(bpy.data.materials['M_TJ_Break'])
    verts={}
    newnorm={}
    groups=dict(skin=0,panel=0,rim=0)
    for t in tris:
        assert len(t)==3
        centre=sum([out[k]for k in t],V((0.,0.)))/3
        original=source(centre)
        if original is None:continue
        vi,li=original
        v0,v1,v2=[out[k]for k in t]
        if cross(v1-v0,v2-v0)*sign>0:t=list(reversed(t))
        ring=inside(centre,outer) or inside(centre,turn)
        region='panel' if inside(centre,inner) else 'rim' if ring else 'skin'
        blank=inside(centre,clear)
        groups[region]+=1
        info=[]
        for k in t:
            p=out[k]
            w=weights(p,vi)
            assert min(w)>-.00008,(min(w),p,vi)
            z=interp(pts,vi,w)
            alpha=level(p)
            z.y-=sign*depth(p)*alpha
            if k not in verts:
                prior=[a for a in parents[k]if a<len(oldverts)]
                assert len(prior)<=1
                if prior:
                    v=oldverts[prior[0]]
                    v.co=z
                else:v=bm.verts.new(z)
                verts[k]=v
            assert (verts[k].co-z).length<.000003
            normal=interp(normals,li,w).normalized()
            if region=='panel':
                # Keep part of the broad skin normal on this small recessed face.
                # A full slope correction cuts the highlight off at a grazing angle.
                normal.x-=.21*abs(normal.y)*(recess-.0015)/(front-aft)
                normal.normalize()
            info.append((p,w,normal))
        f=bm.faces.new([verts[i]for i in t])
        f.material_index=int(region=='rim')
        f.smooth=region!='rim'
        f.normal_update()
        for loop,(p,w,normal) in zip(f.loops,info):
            newnorm[f,loop.vert]=normal if f.smooth else f.normal.copy()
            for tag,layer in uvl.items():
                pos=interp(uv[tag],li,w)
                if tag=='UV_Cheeks':
                    if region=='panel':
                        a=(p.x-aft)/(front-aft);b=(p.y-1.57)/.268
                        pos=relief((1.05+.106*a,1.627+.211*b),side)
                    elif blank:pos=map_skin(pos,side)
                loop[layer].uv=pos
    for e in list(bm.edges):
        if not e.link_faces and all(v in oldverts for v in e.verts):bm.edges.remove(e)
    assert all(v.is_valid and len(v.link_faces)for v in oldverts)
    assert all(u>0 for u in groups.values())
    bm.normal_update()
    order=[newnorm[(f,l.vert)]if (f,l.vert)in newnorm else fixed[(f,l.vert)]for f in bm.faces for l in f.loops]
    bm.to_mesh(m);bm.free()
    m.update()
    assert not m.validate()
    assert len(order)==len(m.loops)
    m.normals_split_custom_set(order)
    # Blender can snap a nearly coincident custom direction to the new
    # weighted vertex normal where a cut ends. Compensate once on the
    # original boundary loops. Recheck against the parent after saving.
    constrained={ids[j] for j in range(len(ids))
                 if j//12 in (0,4) or j%12 in (0,11)}
    repaired=[]
    for i,loop in enumerate(m.loops):
        if loop.vertex_index not in constrained:continue
        aim=order[i]
        error=aim-m.corner_normals[i].vector
        if error.length>.00030:
            assert error.length<.0008
            repaired.append((i,aim+.25*error))
    if repaired:
        for i,v in repaired:order[i]=v
        m.normals_split_custom_set(order)
    after=stats(m)
    print(side,groups,before,after,flush=True)
    assert before['open_edges']==after['open_edges'] and not after['zero_edges']
    assert after['area']>1.e-10
    return dict(old=before,new=after,regions=groups,rim=outer,inside=inner,clear=clear,
                corrected_loops=len(repaired))

def apply():
    assert bpy.app.background and s.frame_current==1
    recess,seam=.018,.0024
    sides={}
    for key,sg in (('R',-1),('L',1)):
        mesh=s.objects['SM_TJ_Cheek_'+key].data
        assert tuple(mesh.uv_layers.keys())==('UV_Base','UV_Cheeks','UV_V04_Intake')
        sides[key]=cheek(key,sg,recess,seam)
    return dict(estimated_recess=recess,edge=seam,sides=sides)
