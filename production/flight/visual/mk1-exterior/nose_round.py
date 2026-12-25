"""V23 • Rounder radome and a continuous transition to the forward skin.

The external contour is a visual fit to several front and side images. All
offsets below refer to the inherited illustration. The original rings, tip
and width are retained. The cockpit, screen and animated leaves stay fixed.
"""
from math import pi, sin
from mathutils import Vector as V
from cutline import get, clamp, interp, lerp

# Corrections at existing body rings. Keep the lower seam at the gear opening
# stationary, and ease the upper line below the forward edge of the glazing.
JOIN=4.82
TOP=[(4.1,0.),(4.244,0.),(4.388,0.),(4.532,0.),(4.676,.005),(JOIN,.020)]
LOW=[(4.156,0.),(4.244,-.0018),(4.388,-.0127),(4.532,-.0276),(4.676,-.0395),(JOIN,-.044)]
AXIS=[(4.1,1.915),(4.244,1.91034),(4.388,1.90436),(4.532,1.89721),
      (4.676,1.88904),(JOIN,1.88)]
SIZE=[(4.1,.463),(4.244,.45464),(4.388,.44563),(4.532,.43490),
      (4.676,.42138),(JOIN,.404)]

def body_shift(x,z):
    if x<=4.10001:return 0.
    x=min(x,JOIN)
    u=(z-interp(AXIS,x))/interp(SIZE,x)
    bot=0. if x<=4.15601 else interp(LOW,x)
    return lerp(bot,interp(TOP,x),clamp(.5+.5*u))

def refit_plates():
    # The two pale tongue patches spanned bends in the old skin. Split
    # the existing quads along those bends so both tabs follow the surface.
    import bmesh
    from mathutils.bvhtree import BVHTree
    hull=get('Body').data
    hull.calc_loop_triangles()
    skin=BVHTree.FromPolygons([v.co for v in hull.vertices],
        [tuple(t.vertices) for t in hull.loop_triangles],all_triangles=True)
    plate=get('V1_ChinPair').data
    bm=bmesh.new()
    bm.from_mesh(plate)
    try:
        assert len(bm.faces)==8
        for x in (4.244,4.676):
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                dist=1.e-6,plane_co=(x,0,0),plane_no=(1,0,0))
        assert len(bm.faces)==16
        for v in bm.verts:
            x,y,z=v.co
            p=skin.ray_cast((x,y,1.18),(0,0,1.))[0]
            assert p and abs(p.z-z)<.08
            v.co.z=p.z-.00054
        bm.normal_update()
        bm.to_mesh(plate)
    finally:bm.free()
    plate.update()
    distances=[]
    plate.calc_loop_triangles()
    for tri in plate.loop_triangles:
        u,v,w=[plate.vertices[i].co for i in tri.vertices]
        for i in range(9):
            for j in range(9-i):
                p=u+(i/8.)*(v-u)+(j/8.)*(w-u)
                hit=skin.ray_cast(p,(0,0,1.))[0]
                assert hit is not None
                distances.append(hit.z-p.z)
    assert .00005<min(distances)<=max(distances)<.0015,(min(distances),max(distances))
    return dict(samples=len(distances),clear=[min(distances),max(distances)])

def apply():
    changes={}
    def move(name,dz,gate=lambda p:True):
        obj=get(name)
        assert obj.parent.name in ('TJ • Root','SM_TJ_Body') and obj.matrix_local.is_identity,name
        if obj.type=='CURVE':
            assert all(s.type=='POLY' for s in obj.data.splines)
            points=[p for s in obj.data.splines for p in s.points]
        else:points=obj.data.vertices
        n=0
        for p in points:
            if gate(p.co):
                a=dz(p.co)
                if abs(a)>1e-7:
                    p.co.z+=a
                    n+=1
        if n:
            if obj.type=='MESH':obj.data.update()
            changes[name]=n

    # Preserve the original angular sampling, including the small last ring.
    nose=get('Nose').data
    assert len(nose.vertices)==640
    for i in range(40,640,40):
        ring=nose.vertices[i:i+40]
        x=ring[0].co.x
        assert max(abs(v.co.x-x)for v in ring)<1e-5
        low,high=min(p.co.z for p in ring),max(p.co.z for p in ring)
        mid=(low+high)*.5
        t=clamp((x-JOIN)/(6.6-JOIN))
        radius=max(p.co.y for p in ring)*lerp(.449/.465,1.,t)
        # Ease the tangent on both sides of the contrasting rim.
        radius+=.0029*sin(pi*clamp((x-JOIN)/.405))**1.5
        centre=mid+.001*(1-t)+.010*sin(pi*t)
        for v in ring:
            angle=(v.co.z-mid)/(high-mid)
            # Tuck the crown down where it meets the unmodified windscreen.
            # Fade the offset over the forward skin, keeping both endpoints.
            v.co.z=centre+radius*angle-.013*(1.+angle)*(1.-t)**3
    nose.update()
    changes['Nose']=600

    # Match the last body ring, the hairline and the painted details.
    def bond(p):return body_shift(p.x,p.z)
    for name in ('Body','NoseJoin','V2_KeelTrim','BentBase','BentSeal'):
        move(name,bond)
    for side in 'LR':
        for name in ('V1_Service_','V1_Cheek_','SkinBreak0_'):
            move(name+side,bond)
        h=body_shift(4.749,2.12)
        for name in ('NoseTab_','NoseLine_'):move(name+side,lambda p:h)
    move('LowerBlade',lambda p:body_shift(4.483,1.46))

    plates=refit_plates()
    changes['V1_ChinPair']=len(get('V1_ChinPair').data.vertices)
    join=get('NoseJoin').data
    assert abs(join.bevel_depth-.0065)<1e-6
    join.bevel_depth=.0035
    rim=[v.co for v in get('Body').data.vertices if abs(v.co.x-JOIN)<1e-5]
    line=get('NoseJoin').data.splines[0].points
    assert len(rim)==len(line)==40
    corners=[p.co.copy() for p in nose.vertices[600:640]]
    residual=max(min((p-v).length for v in corners)for p in rim+[V(p.co[:3])for p in line])
    assert residual<.000005,residual
    return dict(vertices=changes,edge_error=residual,plates=plates)
