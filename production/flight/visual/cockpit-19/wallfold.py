"""C19 folded linings. All lengths are in model millimetres.

The sloping lap and the change of section below it are readings of DDR 2019
and Udayblr 2016. Stations, profiles, paint and head details are provisional.
The existing C14 tops stay intact. Six new V87 swatches sit in spare C08 space.
"""
from math import cos, hypot, sin


def _ceiling(x):
    """Underside of the narrow ledge, sampled from V86 at frame one."""
    if x < 3000:
        return 2312 + (3000-x)*9/140
    if x < 3208:
        return 2312 - (x-3000)*8/208
    return 2304 - (x-3208)*18/260


def _fold(wall, rows, *, under, tag):
    """Run the closed section along x, with the UV seam on its hidden return."""
    shape = wall.shape
    first = len(shape.faces)
    wall.rows(rows, 'paint')
    last = len(shape.faces)-1
    n = len(rows[0])
    # Turn the continuous strip so longitudinal distance runs across
    # the map and only the painted, forward-facing arc uses its height.
    limit = max(u for u,v in shape.uvs[first+under])
    for i in range(first+1,last):
        section = (i-first-1) % n
        if section < under:
            shape.patches[i] = ('paint', tag)
            shape.uvs[i] = [(v,1.-u/limit) for u,v in shape.uvs[i]]
        else:
            shape.patches[i] = ('frame', None)
            shape.smooth[i] = False
    for i in (first,last):
        shape.patches[i] = ('frame', None)


def _liner(wall, left):
    # Each point is (absolute lateral position, drop from ledge). The long
    # face breaks inward into a tighter fold, then curls back under the hem.
    # Only the outboard tip of the hidden return widens, in the narrow space
    # between ConsoleRail and TubSide where InnerRail is exposed from below.
    def ring(x, tip=296.94, scale=1):
        profile = [
            (tip-.32,.62), (295.19,.62), (294.63,.79), (294.22,1.17),
            (293.92,1.8125), (289.86,14.5), (289.61,15.06), (289.16,15.58),
            (287.49,17.12), (287.13,17.57), (286.94,18.04), (285.35,24.40),
            (285.35,24.76), (285.52,25.05), (285.85,25.20), (286.17,25.10),
            (286.38,24.80), (288.08,18.39), (290.64,15.43), (294.99,2.90),
            (295.50,2.19), (296.16,1.87), (tip-.29,1.87), (tip,1.55), (tip,.93)]
        # Roll the ends up under the ledge. Similar sections keep the long
        # quads planar and preserve real thickness even at the last ring.
        return [(296.8+scale*(y-296.8), .62+scale*(d-.62), x) for y,d in profile]

    aft = 2897 if left else 2902
    rows = [ring(aft,scale=.84), ring(aft+6,scale=.955), ring(aft+15),
            ring(3000), ring(3183), ring(3197,299.18), ring(3208,299.18),
            ring(3225,299.18), ring(3239), ring(3400), ring(3410,scale=.97),
            ring(3418,scale=.89), ring(3423,scale=.79), ring(3425,scale=.72)]
    _fold(wall, rows, under=16, tag='fold:L' if left else 'fold:R')


def _lap(wall, left):
    # Only the leading and trailing lips are raked. Keep the long flats
    # straight and roll the paint around both ends before the dark cut face.
    aft, fore, start_slope, end_slope = ((3137,3320,.50,.22) if left
                                        else (3227,3336,.34,-.27))
    profile = [
        (292.30,1.93), (291.84,2.4375), (288.20,13.8125),
        (287.95,14.32), (287.52,14.86), (286.05,16.19),
        (285.65,16.70), (285.39,17.28), (285.16,18.41),
        (285.17,18.98), (285.40,19.39), (285.85,19.60),
        (286.95,19.60), (287.45,17.97), (290.18,15.24),
        (294.06,3.09), (294.33,1.93)]

    def ring(x, slope, roll):
        return [(y + (roll if i < 12 else 0), d, x+slope*(d-13))
                for i,(y,d) in enumerate(profile)]

    bevel = [(0,.92), (.22,.37), (.62,.08), (1.06,0)]
    rows = [ring(aft+x,start_slope,r) for x,r in bevel]
    if left:
        rows.append(ring(3208,0,0))
    rows.extend(ring(fore-x,end_slope,r) for x,r in reversed(bevel))
    _fold(wall, rows, under=12, tag='lap:L' if left else 'lap:R')


def _fixing(wall, x, drop, style, angle):
    # Turn the head in the plane of its own facet, with the washer and
    # crown in one shell. A very shallow peened head sits on the lower hem.
    if style == 'flush':
        k, y = .25, 286.94-.25*(drop-18.04)
    else:
        k, y = .32, (294.50 if style == 'aft' else 292.62) - .32*drop
    scale = 1/hypot(1,k)
    c,s = cos(angle),sin(angle)

    def local(u,v,h):
        t = s*u+c*v
        return y-scale*(h+k*t), drop+scale*(t-k*h), x+c*u-s*v

    seat = wall.space(local)
    if style == 'flush':
        seat.turn(0,0,[(-.26,1.55),(.09,1.55),(.34,1.21),(.42,.83)],
                  'darkmetal',n=10)
        return
    if style == 'nut':
        seat.turn(0,0,[(-.40,3.34),(.16,3.34),(.41,3.05)],'darkmetal',n=12)
        seat.turn(0,0,[(.15,2.62),(1.34,2.62),(1.65,2.23)],
                  'steel',n=6,smooth=False)
        return
    metal, mark = (('steel','slot') if style == 'slot' else ('darkmetal','fastener'))
    radius = 2.20 if style == 'aft' else 2.53
    first = len(wall.shape.faces)
    n = 12
    seat.turn(0,0,[(-.33,radius),(.12,radius),(.27,radius-.22),
                   (.31,radius-.55),(.69,radius-.62),(.89,radius-.91)],
              metal,n=n,tile=mark)
    wall.shape.patches[first+1:first+1+3*n] = [('frame',None)]*(3*n)


def apply(controls):
    """Append only to the two existing C08 Shape instances, in place."""
    from forms import Part

    for side, sign in (('L',1), ('R',-1)):
        left = side == 'L'
        wall = Part(controls.parts['RailInsert_'+side],
                    lambda y,d,x,s=sign: (x,s*y,_ceiling(x)-d))
        _liner(wall,left)
        _lap(wall,left)
        if left:
            heads = [(3101,12.8,'aft',-.34), (3128,19.75,'flush',0),
                     (3151,11.6,'slot',.77), (3180,11.6,'nut',.13),
                     (3304,11.6,'cross',-.25)]
        else:
            heads = [(3149,13,'aft',.43), (3215,20.6,'flush',0),
                     (3243,11.5,'cross',.18), (3276,11.5,'nut',.39),
                     (3313,11.5,'slot',-.53)]
        for head in heads:
            _fixing(wall,*head)
