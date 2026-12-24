"""Fair the port face of the fin foot directly into its host skin.

The highlight and shadow behind the silver opening persist in 0100,
0104 and 0296. No equally clear relief on the opposite side in 0841.
The curve below is drawn in model space, including its estimated depth.
"""
from math import atan2, tau, pi, cos, sin, hypot
import bmesh
import bpy
from mathutils import Vector


def smooth(x):
    t=min(1.,max(0.,x))
    return t*t*(3.-2.*t)


def delta(x,y,z):
    t=(-x-4.312)/1.353
    if not (0.<t<1. and y>0.):return 0.
    axis=2.705 + .017*t - .016*sin(pi*t)
    radius=.009 + .078*sin(pi*t**1.255)**.726
    r=(z-axis)/radius
    if abs(r)>=1.:return 0.
    # Gradual lead-in, quicker release toward the rudder. Short rounded
    # crest with a longer shadowed lower side. Keep a soft skin join.
    envelope=sin(pi*t**1.167)**1.048
    # Keep a slim ridge through the fore taper. Seen on the port side
    # in low direct light, judged again with the default broad key.
    arc=(1-r*r)**1.86
    ridge=(1-r*r)**8.25
    return .056*envelope*(.815*arc+.185*ridge)*(1+.53*r)


def apply():
    obj=bpy.context.scene.objects['SM_TJ_FinBase']
    g=obj.data
    assert obj.parent.name=='TJ • Root' and g.users==1
    assert len(g.vertices)==1134 and len(g.uv_layers)==3
    assert (obj.matrix_local.translation).length<1e-5
    bm=bmesh.new()
    try:
        bm.from_mesh(g)
        original=list(bm.verts)
        def v(i,j):return original[i*40+(j%40)]
        # Preserve the section endpoints outside the work area. No changes
        # to the opposite half or the cap and chute surround behind it.
        rings=range(7,17)
        def profile(i):
            return (v(i,0).co.x,v(i,0).co.y,v(i,0).co.z,
                    v(i,10).co.z-v(i,0).co.z)
        basis=list(map(profile,rings))
        lower,upper=-3,8
        quads=[]
        for i in rings[:-1]:
            for j in range(lower,upper):
                f=bm.faces.get((v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1)))
                assert f and f.material_index==0
                quads.append(f)
        edges={e for f in quads for e in f.edges}
        start=len(bm.verts)
        bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=6,
                                  use_grid_fill=True,use_only_quads=True)
        assert len(bm.verts)>start+1800
        moved=0
        peak=0.
        for vertex in bm.verts:
            x,y,z=vertex.co
            if not basis[-1][0]<x<basis[0][0] or y<0.:continue
            index=next(i for i in range(len(basis)-1)if basis[i+1][0]<=x<=basis[i][0])
            a,b=basis[index:index+2]
            t=(x-a[0])/(b[0]-a[0])
            _,ry,zc,rz=[p+(q-p)*t for p,q in zip(a,b)]
            theta=atan2((z-zc)/rz,y/ry)
            j=theta*40/tau
            if j<=lower or j>=upper:continue
            # Preserve the smooth highlight of the large original sections
            # across the denser patch. Fade back to the exact old boundary.
            mix=smooth((j-lower)/1.1)*smooth((upper-j)/1.1)
            mix*=smooth((basis[0][0]-x)/.22)*smooth((x-basis[-1][0])/.17)
            y+=mix*(ry*cos(theta)-y)
            z+=mix*(zc+rz*sin(theta)-z)
            d=delta(x,y,z)
            vertex.co=Vector((x,y+d,z))
            if d>0.:
                peak=max(peak,d)
                moved+=1
        assert moved>330 and peak>.036
        # The quads immediately outside the patch now have six inline
        # edge points apiece. Give each a centre so triangulation on the
        # long edges cannot double back into its neighbour.
        join=[f for f in bm.faces if len(f.verts)==10]
        assert len(join)==2*(len(rings)-1+upper-lower)
        bmesh.ops.poke(bm,faces=join,center_mode='MEAN_WEIGHTED')
        bm.normal_update()
        bm.to_mesh(g)
        g.update()
    finally:bm.free()
    assert not g.validate() and len(g.uv_layers)==3
    return dict(target=obj.name,patch=len(g.vertices)-start,shaped=moved,
                sources=['0100','0104','0296','0841'],
                note='Left only. Width and depth are visual estimates, other side unconfirmed.')
