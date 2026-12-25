"""V80 · carry the underside of the closed cover farther aft in profile.

The small tab pair on LA-5022 in 0100 and 0101 frames the turn at the
bottom. Compare LA-5012 in f03780 and LA-5021 in 0841 from the other side.
This is a visual fit only. All coordinates belong to the V79 model.
"""
from math import hypot
from cutline import get,clamp


def shape(side):
    ob=get('V1_ChuteClosed_'+side)
    me=ob.data
    assert me.users==1 and not ob.modifiers
    assert len(me.vertices)==(714 if side=='L' else 750)
    moved=[]
    keep=0
    for v in me.vertices:
        x,y,z=v.co
        d=-6.385-x
        if z>=2.694-1e-6 or d<1e-6:
            keep+=1
            continue
        # Expand the existing rounds down low. The constant linear
        # share retains a soft corner and space between the two skins.
        r=clamp(hypot(d/.103,y/.1491))
        t=clamp((2.694-z)/.030)
        weight=.65+.14*min(1.,(y/(.1491*r))**2)
        shift=weight*t*t*(3.-2.*t)*d*((1.-(1.-r)**3.7)/r-1.)
        v.co.x=x-shift
        if x!=v.co.x:
            moved.append(x-v.co.x)
    me.update()
    assert not me.validate() and min(moved)>0 and max(moved)<.045
    return dict(fixed_rim_and_top=keep,shifted=len(moved),largest=max(moved),
                profile=[round(-6.385-me.vertices[i*17].co.x,6) for i in range(1,11)])


def apply():
    out={side:shape(side) for side in 'LR'}
    p=out['L']['profile']
    assert p==out['R']['profile'] and all(a<b for a,b in zip(p,p[1:]))
    return out
