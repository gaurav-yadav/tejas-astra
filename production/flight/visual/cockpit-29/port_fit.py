"""The pale fitting is fixed to the left deck. Preserve its foot and rolled end."""
from math import cos, sin, atan

NAME='SidePanel_L'
FIRST=4800
DX,DY=22.,5.
LIFT=1.
SPAN=.84
RADIUS=.96


def centreline(z):
    t=min(1.,max(0.,(z-2281.)/39.6))
    return t*t*(3.-2.*t)


def point(i,p):
    x,y,z=p
    if i<FIRST:
        return p
    if i<4992:
        phase=centreline(z)
        return x+DX*phase,y+DY*phase,z+LIFT*phase
    if i>=5688:
        # Keep the little washer round as the upper stem slopes forward.
        z0,x0=2311.2,3317.9
        t=(z0-2281.)/39.6
        slope=6.*t*(1.-t)/39.6
        a=atan((DX*slope-.04)/(1.+LIFT*slope))
        phase=centreline(z0)
        return (x0+DX*phase+(x-x0)*cos(a)+(z-z0)*sin(a),
                y+DY*phase,z0+LIFT*phase-(x-x0)*sin(a)+(z-z0)*cos(a))
    h=262.7-y
    # The near cheek stays with the stem. Shorten the portion after its band.
    reach=h if h<4. else 4.+SPAN*(h-4.)
    return (3316.57+DX-.094*reach+(x-3316.57+.094*h)*RADIUS,262.7+DY-reach,
            2330.6+LIFT+.047*reach+(z-2330.6-.047*h)*RADIUS)


def adjust(kit):
    # Rebuild the small C19 fitting in isolation. The solid offsets alone
    # cannot tell a partially bent stem or a swapped insert from the original.
    import forms, pale
    reference=forms.Kit()
    reference.part(NAME)
    pale.apply(reference)
    source=reference.parts[NAME]
    side=kit.parts[NAME]
    vertex,face=4576,3670
    solids=[(vertex+v,n,face+f,m) for v,n,f,m in source.solids]
    if (len(side.solids)!=87 or side.solids[79:]!=solids or
        side.vertices[vertex:]!=source.vertices or
        side.patches[face:]!=source.patches or side.uvs[face:]!=source.uvs or
        side.smooth[face:]!=source.smooth or
        [tuple(i-vertex for i in row) for row in side.faces[face:]]!=
        [tuple(row) for row in source.faces]):
        raise ValueError('Expected the original C19 upright')
    side.vertices[FIRST:]=[point(i,p) for i,p in enumerate(side.vertices[FIRST:],FIRST)]
