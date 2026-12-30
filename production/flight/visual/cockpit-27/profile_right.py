"""Shape the front roll without moving the sides, base seam or strap exit."""
from math import isclose

PAD='SM_TJ_Bolster_R'
HEM='SM_TJ_In_SideHem_R'
SOFT=(PAD,HEM)


def move(x,y,z):
    # Root coordinates of the existing V86 crown in artist millimetres.
    if x<=3020. or z<=2270.:
        return x,y,z
    h=min(1.,(z-2270.)/80.)
    u=min(1.,(x-3020.)/126.5)
    weight=h*h*(3.-2.*h)*u*u*(2.-u)
    lateral=-y-164.
    # Drop the whole crown uniformly across each ring. A lateral tilt pulled
    # two triangles of the seam cord through the hem near its forward end.
    return x,y+.18*weight*lateral,z-weight*38.


def apply(cloth):
    """Warp both layers by the same continuous field. Carry the seam and thin cords."""
    for key in SOFT:
        piece=cloth.parts[key]
        if len(piece.vertices)!={PAD:3510,HEM:1104}[key]:
            raise ValueError('Unexpected right bolster or binding')
        high=max(p[2] for p in piece.vertices if 3123.4<p[0]<3123.6)
        if not isclose(high,{PAD:2364.97,HEM:2365.43}[key],abs_tol=.02):
            raise ValueError('Use the inherited V86 taper exactly once')
        piece.vertices[:]=[move(*pt) for pt in piece.vertices]
