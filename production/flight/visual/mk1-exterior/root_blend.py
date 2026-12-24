"""V15 • Small rounding on the high line of the old fixed wing.

The upper red rule should read as a shallow bend as in the LA-5018
bank. The old skin joined two long runs at one row of vertices. Work
within their shared patch, preserving the leading and aft silhouettes.
All distances here refer to the game mesh. No section data are implied.
"""
import bpy,bmesh
from mathutils import Vector
from cutline import get,clamp

def ease(t):
    t=clamp(t)
    return t*t*(3.-2.*t)

def arch(side):
    obj=get('Wing_'+side)
    skin=obj.data
    assert skin.users==1 and len(skin.vertices)==(531 if side=='L' else 532)
    bm=bmesh.new()
    try:
        bm.from_mesh(skin)
        bm.verts.ensure_lookup_table()
        edges=[];rows=[]
        # The first two rings straddle the small step. Subsequent rings
        # follow the same pair of exposed upper chords.
        for j in [94,111,*range(128,324,15)]:
            a,b,c=[bm.verts[k] for k in (j-1,j,j+1)]
            assert a.co.x>b.co.x>c.co.x and a.co.y==b.co.y==c.co.y
            edges.extend([bm.edges.get((a,b)),bm.edges.get((b,c))])
            assert all(e is not None for e in edges)
            rows.append((a.co.copy(),b.co.copy(),c.co.copy()))
        # Add short intervals without interpolating between UV islands.
        # Only the height changes. Keep all projected original vertices.
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=5,use_grid_fill=True,
                                  smooth=0.,use_smooth_even=False)
        delta=[]
        for a,b,c in rows:
            turn=(b.z-c.z)/(b.x-c.x)-(a.z-b.z)/(a.x-b.x)
            f=ease((abs(b.y)-.868)/.241)*ease((2.7-abs(b.y))/.89)
            width=min(.991,.94*(a.x-b.x),.62*(b.x-c.x))
            for v in bm.verts:
                p=v.co
                d=abs(p.x-b.x)
                if abs(p.y-b.y)>1e-5 or d>=width:continue
                q=a if p.x>=b.x else c
                if abs(p.z-b.lerp(q,(p.x-b.x)/(q.x-b.x)).z)>1e-5:continue
                # A tangent quadratic between the two original straight
                # segments. The last rows fade into the shallower outer skin.
                dz=.25*max(turn,0.)*width*(1-d/width)**2*f
                if dz>1e-7:
                    p.z-=dz
                    delta.append(dz)
        assert 40<len(delta)<160 and .022<max(delta)<.054
        bm.normal_update()
        bm.to_mesh(skin)
    finally:
        bm.free()
    skin.update()
    assert not skin.validate()
    assert len(skin.uv_layers)==5
    return dict(vertices=len(skin.vertices),moved=len(delta),peak=max(delta))

def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    records={s:arch(s) for s in 'LR'}
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    for side in 'LR':
        dots=get('V1_SkinWing_'+side)
        wing=get('Wing_'+side)
        assert dots.parent==wing and dots.data.users==1
        basis=dots.matrix_world.inverted()@wing.matrix_world
        assert max(abs(basis[i][j]-(1 if i==j else 0)) for i in range(4) for j in range(4))<1.e-6
        evaluated=wing.evaluated_get(graph)
        # The separate pale and dark discs are seated in upper_finish.
        for f in dots.data.polygons:
            if f.material_index:continue
            for i in f.vertices:
                p=dots.data.vertices[i].co
                ok,hit,n,j=evaluated.ray_cast((p.x,p.y,3.),(0,0,-1))
                assert ok and n.z>.73 and evaluated.data.polygons[j].material_index==0
                p.z=hit.z+.00033
        dots.data.update()
    return records
