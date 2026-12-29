"""V89 trial. Stepped inboard facing on the right tray, in artist millimetres.

The oblique photograph suggests pale trim and a short overlap. Its dimensions,
breaks and fastener count are provisional. Keep the V86 recess and the old tab.
"""
import forms

PART='AftBank_R'


def _shield(side, x0, x1, bottom, top, side0, side1, radius, finish):
    """Folded panel with short diagonal ends and a narrow change of slope."""
    def ring(d,trim):
        a=x0+trim
        b=x1-trim
        floor=bottom+trim
        high=top-trim
        r=radius-.5*trim
        return [(x,h,d) for x,h in (
            (a,floor+r), (a+r,floor), (b-1.35*r,floor), (b,floor+1.35*r),
            (b,high-.65*r), (b-.65*r,high), (a+.75*r,high), (a,high-.75*r))]
    # The thin end strap leaves less depth than the backing plate.
    bevel=min(.25,(side1-side0)*.34)
    if bevel<.12:
        raise ValueError('Insufficient space between cap planes')
    side.rows([ring(side0,bevel),ring(side0+bevel,0.),ring(side1-bevel,0.),ring(side1,bevel)],
              finish,smooth=False)


def apply(controls):
    shape=controls.parts[PART]
    if len(shape.solids)!=119 or shape.solids[45][1]!=32:
        raise ValueError('Expected the V86 tray before the flange')
    side=forms.Part(shape,lambda x,h,d:(x,-190.65+d,2265+.065*(x-3196)+h))
    # Bottom gasket is partly buried in the original lid. The two bright
    # facets above it stop clear of the projecting tongue at x = 3196.55.
    _shield(side,3198.25,3237.5,-5.9,1.72,-1.4,.58,1.33,'black')
    _shield(side,3198.85,3237.05,-4.62,2.23,.12,1.10,1.14,'darkmetal')
    _shield(side,3228.55,3236.75,-3.82,1.77,.92,1.48,1.01,'frame')
    for x,d in ((3203.35,1.10),(3232.5,1.48)):
        side.turn(x,-1.25,[(d-.14,1.35),(d+.10,1.34),(d+.19,1.19),
                            (d+.19,.99),(d+.06,.94)],'black',12,tile='slot')
        side.shape.patches[-1]=('darkmetal','slot')

    # A thin pale return wraps over the crest and fades down at both ends.
    # The wider vertical face stays dark when looking across from the seat.
    cap=side.space(lambda d,h,x:(x,h,d))
    section=((-2.70,2.94),(-.12,1.05),(.83,1.05),(1.18,1.31),
             (1.18,2.77),(.61,3.55),(-.16,3.94),(-2.42,3.94),(-2.76,3.61))
    cap.rows([[(d,h-fall,x) for d,h in section]
              for x,fall in ((3199.57,1.0),(3200.46,.21),(3201.19,0.),
                             (3225.98,0.),(3227.43,.18),(3228.32,1.02))],
             'paint',smooth=False)
