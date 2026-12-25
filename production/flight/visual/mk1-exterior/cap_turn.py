"""V80 · soften the lower outline between the existing rings of the closed cover.

Insert one intermediate loop for each of the four most visible turns.
Leave the seam at the fixed housing on its original straight spans.
"""
import bmesh
from cutline import get


def smooth(side):
    me=get('V1_ChuteClosed_'+side).data
    bm=bmesh.new()
    bm.from_mesh(me)
    n=len(bm.verts)
    assert n==(714 if side=='L' else 750)
    bm.verts.ensure_lookup_table()
    cuts=[]
    dest={}
    def key(p):
        return tuple(round(c,4)for c in p)
    for first in (0,357):
        for row in range(1,5):
            for col in range(17):
                i=first+17*row+col
                a,b,c,d=[bm.verts[i+17*k] for k in (-1,0,1,2)]
                cuts.append(bm.edges.get((b,c)))
                half=(b.co+c.co)*.5
                # Cubic interpolation in the direction of the profile.
                # Blend to the unaltered rim before reaching the join.
                lift=(b.co+c.co-a.co-d.co)/16.
                if row==1:
                    lift=(2.*c.co-b.co-d.co)/8.
                dest[key(half)]=half+lift*min(1.,(16-col)/4.)
    assert len(dest)==len(cuts)==136
    bmesh.ops.subdivide_edges(bm,edges=cuts,cuts=1,use_grid_fill=True)
    bm.verts.index_update()
    assert len(bm.verts)==n+len(dest)
    for v in bm.verts:
        if v.index>=n:
            v.co=dest.pop(key(v.co))
    assert not dest and all(e.is_manifold for e in bm.edges)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.update()
    assert not me.validate() and len(me.vertices)==n+136
    return dict(vertices=len(me.vertices),loops=4)


def apply():
    return {side:smooth(side) for side in 'LR'}
