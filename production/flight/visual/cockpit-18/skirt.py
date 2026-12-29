"""Resolve the black seam on the fixed right tray. Artist space in model mm."""

RECESS=.8
SKIRT,EDGE=45,46


def apply(controls):
    shape=controls.parts['AftBank_R']
    start,count,_,_=shape.solids[SKIRT]
    rail,n,_,_=shape.solids[EDGE]
    if (count,n)!=(32,48) or rail!=start+count:
        raise ValueError('Unexpected lower right tray')
    for i in (0,7):
        for level in (1,2):
            if any(shape.vertices[base+i+8*level][1]!=-192 for base in (start,rail)):
                raise ValueError('Expected uncorrected skirt and upper tray')
    # The continuous inboard skirt wall coincides with the apron of the
    # stepped lid. Recess the wall and both chamfers, keeping the deck edge
    # and the outer-side support fixed. This leaves a small shadow reveal.
    for ring in range(4):
        for index in (0,7):
            i=start+8*ring+index
            x,y,z=shape.vertices[i]
            shape.vertices[i]=(x,y-RECESS,z)
