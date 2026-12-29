"""V85 lower right deck, fixed artwork in the C08 millimetre frame.

DDR 2019 suggests the pale break, two close ranks and darker rotary forms.
Counts, spacing, colours and all marks are visual estimates. No new legends.
"""
from math import cos, radians, sin, tau

import bank


PITCH = 14.8


def _tail(part):
    """Keep the two narrow C13 groups from aft.py and their printed caps."""
    stock = bank.station().parts['AftBank_R']
    if stock.solids[45][:2] != (2400, 64):
        raise ValueError('Check the C13 split before the lower tray support')
    for i, (v, n, f, count) in enumerate(stock.solids[:45]):
        verts = stock.vertices[v:v+n]
        # Draw the three leading edges and two flush heads back along the
        # old slope. Leave the narrow control positions and all radii alone.
        if i in (0, 21, 23, 25, 26):
            verts = [(x-4.6, y, z-4.6*12/199) if x > 3144 else (x, y, z)
                     for x, y, z in verts]
        # The aft rings are behind the bolster. Keep every profile break
        # and every other spoke, except for the original six-sided nuts.
        spokes = len(stock.faces[f])
        if i not in (0, 1, 6, 12, 18, 19, 20, 21, 26) and spokes > 6:
            rings = [verts[j:j+spokes:2] for j in range(0, n, spokes)]
            finish, tag = stock.patches[f+count-1]
            part.rows(rings, finish, smooth=stock.smooth[f+1], tile=tag)
            # Reuse the original slotted heads, scale and rotated indices.
            base = part.shape.solids[-1][0]
            top = f+count-1
            uv = dict(zip(stock.faces[top], stock.uvs[top]))
            part.shape.uvs[-1] = [uv[v+2*(k-base)] for k in part.shape.faces[-1]]
            continue
        faces = slice(f, f+count)
        part.shape.append(verts, [tuple(k-v for k in face) for face in stock.faces[faces]],
                          stock.patches[faces], stock.uvs[faces], stock.smooth[faces])


def _band(part, course, finish):
    """Change the finish on one complete turn of the last closed loft."""
    shape = part.shape
    _, _, f, _ = shape.solids[-1]
    n = len(shape.faces[f])
    start = f + 1 + course*n
    shape.patches[start:start+n] = [(finish, None)]*n


def _bridge(part, deck):
    # The inboard skirt reaches the floor beside the cushion. Its diagonal
    # forward end disappears into the widening C13 sidebox below the step.
    def skirt(b, h):
        points = [(-43+b, 3156), (-39, 3151+b), (-2, 3151+b),
                  (2-b, 3155), (2-b, 3224-b), (-38, 3239-b),
                  (-41, 3239-b), (-43+b, 3236)]
        return [(x, -235-u, h) for u, x in points]

    part.rows([skirt(1., 2137), skirt(0, 2138.3), skirt(0, 2253.9),
               skirt(1., 2255)], 'panel', smooth=False)

    # CabinSide_R closes the apparent space before TubSide_R. The widest
    # turn stops at 270.4, leaving 1.1 mm to the cabin liner at 271.5.
    def edge(h, inner, outer, end):
        a, b = 3150.25+end, 3240.4-end
        return [(u, x, h) for u, x in (
            (inner, a+3), (inner+3, a), (outer-3, a), (outer, a+3),
            (outer, b-3), (outer-3, b), (inner+3, b), (inner, b-3))]

    deck.rows([edge(-18, -41, 32, 1.5), edge(-17, -43, 33, .6),
               edge(-9, -43, 33, .6), edge(-5.1, -44.5, 35.4, 0),
               edge(-3.2, -44.5, 35.4, 0), edge(-2.6, -44, 34.9, .5)],
              'panel', smooth=False)
    _band(deck, 2, 'black')
    _band(deck, 3, 'frame')
    deck.box(-4, 3195.2, -1.49, 77.6, 88, 2.98, 'black', 2.7, .57, 2)

    # Rolled inboard edge. The bevel turns down at each end, leaving the
    # transverse paint strip clear. Give just the upper facet a metal catch.
    lip = deck.space(lambda u, h, x: (u, x, h))
    section = [(-44.35, -3.05), (-41.05, -3.05), (-41.05, 1.88), (-41.4, 2.81),
               (-42.16, 3.25), (-43.2, 3.25), (-44.01, 2.72), (-44.35, 1.8)]
    lip.rows([[(u, h-rake*max(0, h+1), x) for u, h in section]
              for x, rake in ((3152, .65), (3155, 0), (3232, 0), (3235, .65))],
             'frame', smooth=False)
    first = deck.shape.solids[-1][2]+1
    for i in range(3):
        deck.shape.patches[first+8*i+4] = ('darkmetal', None)
    # A single low tab extends under the rolled edge, clear of the cushion.
    deck.box(-46.1, 3191.2, .23, 5.95, 10.7, 1.47, 'darkmetal', 1.38, .36, 1)


def _head(p, u, x, r=1.35, kind='darkmetal'):
    p.turn(u, x, [(-.16, r), (.31, r), (.48, r-.18)], kind, 8, tile='slot')


def _engraving(p, u, x, count, bias):
    # Crop the V84 posts swatch to two or three columns. The tiny marks
    # go on the seat side, leaving a narrow arc above the washer.
    w, length = count*PITCH-.36, 13.43
    p.box(u, x-.9, .39, w, length, 1.12, 'panel', .84, .22, 1, tile='posts')
    uv = p.shape.uvs[-1]
    p.shape.uvs[-1] = [(.5 + (bias + (a-.5)*(w-.44)*17/PITCH)/52,
                        .5 + (.9 - (b-.5)*(length-.44))/(31*.69)) for a, b in uv]


def _paddle(p, u, x, height, lean, colour):
    # Low washer, six flats and a tapered dark socket. One ring borrows
    # the stripe inside lit:B, so it shares the stock green dimming mask.
    green = colour == 'green'
    p.turn(u, x, [(-.18, 4.52), (.55, 4.52), (.94, 4.17)],
           'darkmetal' if green else colour, 10)
    if green:
        p.shape.patches[-1] = ('cap', 'lit:B')
        p.shape.uvs[-1] = [(.35+.3*a, .848+.047*b) for a, b in p.shape.uvs[-1]]
    p.turn(u, x, [(.78, 3.65), (1.86, 3.65), (2.24, 3.22)],
           'steel', 6, smooth=False, phase=.32+u*.019)
    pivot = p.space(lambda a, b, h: (u+a, x+b+lean*max(0, h-3.75), h))
    pivot.turn(0, 0, [(2, 2.73), (2.88, 2.73), (3.98, 1.68),
                      (4.48, 1.28), (height-9.1, 1.15)], 'black', 8)
    _band(pivot, 3, 'darkmetal')

    # A narrow ivory insert follows the front of each paddle around the
    # softened crown. The second rank leans into the gaps in the first.
    contour = [(-.62, -1.75), (.62, -1.75), (1.91, -1.31), (2.35, -.2),
               (2.21, 1.14), (1.41, 1.74), (-1.41, 1.74), (-2.21, 1.14),
               (-2.35, -.2), (-1.91, -1.31)]
    pivot.rows([[(a*k, b*k, height-d) for a, b in contour]
                for d, k in ((9.6, .73), (8.72, .94), (.92, 1.07), (0, .84))],
               'cap', tile='index')
    start = p.shape.solids[-1][2]+1
    for j in (10, 20):
        p.shape.patches[start+j] = ('ivory', None)
    p.shape.uvs[-1] = [(.5+.455*(a-.5), 1-b) for a, b in p.shape.uvs[-1]]


def _rows(deck):
    # A dark step below a single transverse band. The rear edge of the
    # unchanged ConsoleReturn_R begins at x = 3241.
    deck.box(-3.15, 3223.32, 1.79, 75.1, 33.62, 4.1, 'black', 1.58, .43, 2)
    top = deck.space(lambda u, x, d: (u, x, 3.84+d))
    top.box(-3.3, 3238.34, .37, 73.6, 3.48, 1.14, 'paint', .85, .23, 2)
    step = top.space(lambda u, x, d: (u, x, .94+d))
    for u in (-24.8, 13.6):
        _head(step, u, 3238.34, 1.11)

    # Preserve round collars and full-width cap indices. Fit the groups
    # between the lip and liner by adjusting only the transverse spacing.
    _engraving(top, -3-PITCH, 3230.4, 3, 0)
    _engraving(top, -3+1.5*PITCH, 3230.4, 2, 8.5)
    _engraving(top, -8-PITCH, 3216.65, 2, -8.5)
    _engraving(top, -8+PITCH, 3216.65, 2, 8.5)
    face = top.space(lambda u, x, d: (u, x, .95+d))
    forward = [(15.6, .31, 'green'), (15.8, .22, 'red'), (16.2, .32, 'darkmetal'),
               (16.4, .35, 'darkmetal'), (16.6, .28, 'darkmetal')]
    for i, (h, lean, ring) in enumerate(forward):
        _paddle(face, -3+(i-2)*PITCH, 3230.4, h, lean, ring)
    aft = [(19.5, .39), (21.4, .48), (22.2, .54), (22.6, .58)]
    for i, (h, lean) in enumerate(aft):
        _paddle(face, -8+(i-1.5)*PITCH, 3216.65, h, lean, 'darkmetal')
    _head(top, -39, 3215.8, 1.15, 'steel')
    _head(top, 27.4, 3215.8, 1.69, 'steel')


def _wheel(face, u, x, radius, angle, large=False):
    # Dark basal skirt under a faceted grip. Reserve the graduated swatch
    # for the single larger dial behind the two ranks.
    a = radians(angle)
    dial = face.space(lambda i, j, d: (u+radius*(i*cos(a)-j*sin(a)),
                                       x+radius*(j*cos(a)+i*sin(a)), d))
    face.turn(u, x, [(-.15, radius), (.62, radius), (.89, radius-.23)],
              'panel', 20 if large else 16, tile='scale' if large else None)
    k = 1 if large else 1.14
    dial.turn(0, 0, [(.71, .68*k), (1.42, .68*k), (1.86, .59*k),
                     (2.97, .59*k)], 'black', 14)
    _band(dial, 1, 'steel' if large else 'darkmetal')
    n = 30 if large else 18
    height = 12.6 if large else 9
    ring = [(cos(tau*i/n), sin(tau*i/n), i%3==0) for i in range(n)]
    dial.rows([[(c*k*(r-cut*slot), s*k*(r-cut*slot), h) for c, s, slot in ring]
               for h, r, cut in ((2.63, .54, 0), (3.38, .664, .094),
                                 (height-1, .636, .083), (height, .504, 0))],
              'rubber', smooth=False)
    dial.shape.patches[-1] = ('cap', 'index')


def _rotaries(deck):
    deck.box(-11.4, 3192.1, .68, 54.6, 27.1, 1.74, 'panel', 1.7, .36, 2, tile='dialUpper')
    deck.box(-11.4, 3165.4, .68, 54.6, 24.8, 1.74, 'panel', 1.7, .36, 2, tile='dialLower')
    face = deck.space(lambda u, x, d: (u, x, 1.55+d))
    _wheel(face, -11.2, 3192.1, 12.4, 28, True)
    _wheel(face, -20.6, 3165.4, 10.2, 37)
    _wheel(face, 2, 3165.4, 10.2, -21)
    for u in (-35.7, 12.8):
        for x in (3156.6, 3174.1, 3181.8, 3202.45):
            _head(face, u, x)
    for u in (-29.2, 7.4):
        face.turn(u, 3192, [(-.2, 5.1), (.9, 5.1), (1.3, 4.45), (4.2, 4.27),
                            (4.8, 3.48)], 'black', 12)
        _band(face, 1, 'darkmetal')
        face.shape.patches[-1] = ('cap', 'index')

    # The foreshortened dark form outboard of the dials is uncertain.
    # Seat it across a low saddle with a soft rim and a narrow metal turn.
    deck.box(25.7, 3179.3, 1.2, 16, 44, 2.9, 'panel', 2, .45, 2)
    drum = deck.space(lambda a, h, x: (25.7+a, x, 8.7+h))
    drum.turn(0, 0, [(3153, 6), (3154, 7.25), (3165, 7.25), (3166, 8.75),
                     (3167, 9.1), (3194, 9.1), (3195, 8.3), (3196, 8.3),
                     (3197, 9.1), (3203, 9.1), (3204.3, 8)],
              'rubber', 20, side_tile='sleeve')
    _band(drum, 2, 'darkmetal')
    _band(drum, 6, 'black')


def build(kit):
    """Populate AftBank_R alone. Positive u runs outboard, x runs forward."""
    part = kit.part('AftBank_R')
    _tail(part)
    deck = part.space(lambda u, x, d: (x, -235-u, 2265+.065*(x-3196)+d))
    _bridge(part, deck)
    _rows(deck)
    _rotaries(deck)
    if min(y for x, y, z in part.shape.vertices) < -270.5:
        raise ValueError('Check the clearance to CabinSide_R')
