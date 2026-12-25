"""V40 · two inset shoulder grilles.

The oval in 0108 and 0277 sits on the body, above the separate low
shoulder ramp. The five narrow strokes and darker field are visible.
Depth, section and the finish inside are estimates for a game mesh.
"""
from math import pi,cos,sin,copysign
import bpy,bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from warning_step import inside,stats,cross
from cutline import get

# Preserve the projected V1 centre and envelope, with a little skew.
XC=1.039
ZC=2.354
RX=.108
RZ=.046
STEPS=64
DEPTH=.030
POWER=.755
GROUPS={'L':(696,697,736,737),'R':(708,709,748,749)}


def paint(id,rgb,metal,rough):
    key='M_TJ_V40_'+id
    assert key not in bpy.data.materials
    m=bpy.data.materials.new(key)
    m.use_nodes=True
    m.diffuse_color=(*rgb,1.)
    m.roughness=rough
    m.metallic=metal
    bs=m.node_tree.nodes['Principled BSDF'].inputs
    bs['Base Color'].default_value=m.diffuse_color
    bs['Metallic'].default_value=metal
    bs['Roughness'].default_value=rough
    return m


def chart(u,v):
    return V((XC-RX*u-.0024*v,ZC+RZ*v+.0048*u))


def outline(xscale,zscale):
    f=lambda a:copysign(abs(a)**POWER,a)
    return [chart(xscale*f(cos(2*pi*i/STEPS)),zscale*f(sin(2*pi*i/STEPS)))
            for i in range(STEPS)]


def interp(data,keys,values):
    return sum((data[k]*a for k,a in zip(keys,values)),data[keys[0]]*0.)


def gap(pt,polygon):
    def distance(a,b):
        t=(b-a).dot(pt-a)/(b-a).length_squared
        return (pt-a-(b-a)*min(1.,max(0.,t))).length
    return min(distance(a,b)for a,b in zip(polygon,polygon[1:]+polygon[:1]))


def cavity(bm,m,face_ids,sign,channels,cn,normal):
    # Constrain the projected tessellation to all original mesh triangles,
    # including hidden diagonals. Interpolate each side of every UV split
    # separately. Leave every outside boundary in its old position.
    verts=sorted({j for k in face_ids for j in m.polygons[k].vertices})
    assert len(verts)==9 and all(m.polygons[k].material_index==0 for k in face_ids)
    points=[m.vertices[i].co.copy()for i in verts]
    assert all(.84<p.x<1.295 and .64<p.y*sign<.9 and 2.2<p.z<2.46 for p in points)
    coords=[V((v.x,v.z))for v in points]
    refs=[];links=set()
    for tri in m.loop_triangles:
        if tri.polygon_index not in face_ids:continue
        sub=[verts.index(i)for i in tri.vertices]
        refs.append((sub,list(tri.loops)))
        links.update(tuple(sorted((sub[j-1],sub[j])))for j in range(3))
    assert len(refs)==8 and len(links)==16
    edges=sorted(links)
    rings=[outline(*s)for s in [(1.,1.),(.968,.934),(.921,.861),(.894,.814)]]
    heights=[0.,-.0021,-.024,-DEPTH]
    for poly in rings:
        start=len(coords)
        coords+=poly
        edges.extend((start+i,start+(i+1)%len(poly))for i in range(len(poly)))
    pos,_,tris,originals,_,_=delaunay_2d_cdt(coords,edges,[],0,.0000002,True)
    def weight(t,keys):
        x,y,z=[coords[i] for i in keys]
        u,v=y-x,z-x
        d=cross(u,v)
        b=cross(t-x,v)/d
        c=cross(u,t-x)/d
        return (1.-b-c,b,c)
    def depth(p):
        for r,h in zip(rings,heights):
            if gap(p,r)<.0000013:return h
        # The only original vertex inside the perimeter lies in the dark base.
        if inside(p,rings[-1]):return -DEPTH
        assert not inside(p,rings[0]),p
        return 0.
    uv={key:bm.loops.layers.uv[key] for key in channels}
    vlayer=bm.verts.layers.float['TJ_BrakeOverlap']
    bm.verts.ensure_lookup_table()
    old=[bm.verts[i]for i in verts]
    assert all(abs(v[vlayer])<1.e-7 for v in old)
    table={}
    groups=[0]*5
    walls=[]
    for tri in tris:
        assert len(tri)==3
        a,b,c=(pos[j]for j in tri)
        mid=(a+b+c)/3.
        options=[(i,j)for i,j in refs if min(weight(mid,i))>-.000002]
        if not options:continue
        sub,loops=options[0]
        if sign*cross(b-a,c-a)>0:tri=tri[::-1]
        field=sum(inside(mid,polygon) for polygon in rings)
        groups[field]+=1
        samples=[]
        for k in tri:
            pt=pos[k]
            w=weight(pt,sub)
            assert min(w)>-.00006
            if k not in table:
                q=interp(points,sub,w)
                q.y+=sign*depth(pt)
                reused=[t for t in originals[k]if t<len(old)]
                if reused:
                    vert=old[reused[0]]
                    if depth(pt):
                        assert not vert.link_faces
                        vert.co=q
                    else:assert (vert.co-q).length<.000003
                else:vert=bm.verts.new(q)
                vert[vlayer]=0.
                table[k]=vert
            samples.append(w)
        f=bm.faces.new([table[i] for i in tri])
        f.material_index=(0,7,8,8,9)[field]
        f.smooth=True
        if field in (1,2,3):walls.append((field,f))
        for loop,w in zip(f.loops,samples):
            for channel,layer in uv.items():
                loop[layer].uv=interp(channels[channel],loops,w)
            normal[f,loop.vert]=interp(cn,loops,w).normalized()
    # Average around each oval wall, keeping a crisp turn at each step.
    # Weight by corner angle because some of the crossing triangles are
    # very narrow where the rings meet an existing fuselage diagonal.
    bm.normal_update()
    sums={}
    for band,f in walls:
        for loop in f.loops:
            n=sums.setdefault((band,loop.vert),V((0.,0.,0.)))
            n+=f.normal*loop.calc_angle()
    for band,f in walls:
        for loop in f.loops:
            n=sums[band,loop.vert].normalized()
            # Round the inner fold a little without smoothing the outer rim.
            if band in (2,3) and (5-band,loop.vert) in sums:
                n=n.lerp(sums[5-band,loop.vert].normalized(),.21).normalized()
            assert n.dot(f.normal)>.72
            normal[f,loop.vert]=n
    assert min(groups)>0,groups
    return groups

def vanes(sign,side,tree,finish):
    def seat(p,h):
        a=tree.ray_cast((p.x,sign*1.6,p.y),(0.,-sign,0.),1.5)[0]
        assert a is not None and a.y*sign>.65
        a.y+=h*sign
        return a
    def part(stem):
        ob=get(stem+'_'+side)
        assert ob.matrix_local.is_identity and ob.data.users==1
        return ob.data
    oval=part('Oval')
    rim=part('OvalRim')
    assert len(rim.splines)==1 and rim.splines[0].use_cyclic_u
    path=rim.splines[0].points
    path.add(STEPS-len(path))
    for point,p in zip(path,outline(1.,1.),strict=True):
        point.co=(*seat(p,.00047),1.)
    rim.bevel_depth=.00168
    rim.materials[0]=finish[0]

    # Fine cap on each flat vane. The cap and filled return travel together
    # on the root. Irregular shadows come from the walls and actual section.
    points=[];faces=[];slots=[]
    def face(indices,slot):
        slots.append(slot)
        faces.append(indices)
    for j in range(-2,3):
        bar=part('OvalBar'+str(j))
        bar.materials[0]=finish[3]
        bar.bevel_depth=.00174
        u=.313*j
        span=(1.-abs(u)**(2./POWER))**(POWER/2)
        strip=bar.splines[0].points
        assert len(strip)==11
        # The old skin is faceted where it turns over the wing. Seat
        # both ends on it, then give the visible edge one gentle curve.
        # Retain the deeper base on the sampled surface.
        # The blade lean changes the two end heights differently. Carry
        # the raised front edge just into the return at either end.
        def stop(direction):
            a,b=0.,1.
            for _ in range(24):
                x=.5*(a+b)
                if (abs(u+.057*x*direction)/.983)**(2/POWER)+(x/.956)**(2/POWER)<1.:
                    a=x
                else:b=x
            return direction*.5*(a+b)
        levels=[stop(-1.),stop(1.)]
        lo,hi=[seat(chart(u+.057*h,h),-.0026).y for h in levels]
        for i,cap in enumerate(strip):
            v=levels[0]+(levels[1]-levels[0])*i/10.
            t=u+.057*v
            front=seat(chart(t,v),-.0026)
            a=i/10.
            y=lo+(hi-lo)*a+sign*a*(1-a)*(.0171-.0042*a)*span
            offset=y-front.y
            assert -.008<offset*sign<.0013
            front.y=y
            cap.co=(*front,1.)
            base=len(points)
            for n,(w,d) in enumerate(((-.022,-.00275),(.022,-.00275),(.033,-.013),
                                       (.030,-.032),(-.030,-.032),(-.033,-.012))):
                p=chart(t+w,v)
                q=seat(p,d)
                if n in (0,1,2,5):q.y+=offset
                points.append(q)
            if i:
                for n in range(6):
                    a,b=base+n,base+(n+1)%6
                    face([a,b,b-6,a-6],(0,1,1,2,1,1)[n])
            if i in (0,10):face([base+n for n in range(6)],2)

    assert len(oval.vertices)==129 and [a.name for a in oval.uv_layers]==['UV_Base']
    oval.uv_layers.remove(oval.uv_layers[0])
    oval.clear_geometry()
    oval.from_pydata(points,[],faces)
    oval.materials[0]=finish[3]
    for mat in (finish[1],finish[2]):oval.materials.append(mat)
    bm=bmesh.new()
    bm.from_mesh(oval)
    for f,k in zip(bm.faces,slots,strict=True):f.material_index=k
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(oval)
    bm.free()
    oval.update()
    assert not oval.validate()
    uv=oval.uv_layers.new(name='UV_Base')
    # Each blade has a separate strip. Split the closing edge and keep
    # the two end caps clear of its side walls in the otherwise unused UV.
    for f in oval.polygons:
        cap=len(f.vertices)==6
        seam=not cap and max(i%6 for i in f.vertices)-min(i%6 for i in f.vertices)==5
        for i in f.loop_indices:
            v=oval.loops[i].vertex_index
            j,r=divmod(v,66)
            k,n=divmod(r,6)
            if cap:
                theta=n*pi/3
                u=.851+.0091*k+.038*cos(theta)
                t=(j+.5+.257*sin(theta))/5.
            else:
                u=.014+.127*(6 if seam and not n else n)
                t=(j+.05+.09*k)/5.
            uv.data[i].uv=(u,t)
    assert all(abs((uv.data[t.loops[1]].uv-uv.data[t.loops[0]].uv).cross(
        uv.data[t.loops[2]].uv-uv.data[t.loops[0]].uv))>.000001
        for t in oval.loop_triangles)
    return len(oval.polygons)


def apply():
    assert bpy.app.background
    m=get('Body').data
    assert m.has_custom_normals and m.users==1
    assert (len(m.vertices),len(m.polygons),len(m.materials))==(2075,2050,7)
    finish=[paint('Rim',(.100,.131,.151),.327,.408),
            paint('Side',(.120,.149,.172),.265,.485),
            paint('Shade',(.0059,.0086,.011),.012,.811),
            paint('Bar',(.136,.164,.186),.184,.468)]
    before=stats(m)
    uvsets={uv.name:[p.uv.copy()for p in uv.data]for uv in m.uv_layers}
    cn=[v.vector.copy()for v in m.corner_normals]
    m.calc_loop_triangles()
    tree=BVHTree.FromPolygons([v.co.copy()for v in m.vertices],
                              [t.vertices[:]for t in m.loop_triangles],all_triangles=True)
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.faces.ensure_lookup_table()
    remove=set(GROUPS['L']+GROUPS['R'])
    normals={}
    targets=[]
    for f in bm.faces:
        if f.index in remove:
            targets.append(f)
            continue
        for k,l in enumerate(f.loops):
            j=m.polygons[f.index].loop_start+k
            assert m.loops[j].vertex_index==l.vert.index
            normals[f,l.vert]=cn[j]
    for f in targets:bm.faces.remove(f)
    for e in [e for e in bm.edges if not e.link_faces]:bm.edges.remove(e)
    for mat in finish[:3]:m.materials.append(mat)
    counts={}
    for side,sign in [('L',1),('R',-1)]:
        groups=cavity(bm,m,GROUPS[side],sign,uvsets,cn,normals)
        counts[side]=dict(rows=groups,faces=vanes(sign,side,tree,finish))
    bm.normal_update()
    order=[normals[f,l.vert]for f in bm.faces for l in f.loops]
    bm.to_mesh(m)
    bm.free()
    m.update()
    assert not m.validate() and len(order)==len(m.loops)
    m.normals_split_custom_set(order)
    after=stats(m)
    assert before['open_edges']==after['open_edges'] and not after['zero_edges']
    assert after['area']>1.e-11
    return dict(before=before,after=after,sides=counts,materials=[mat.name for mat in finish])
