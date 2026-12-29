"""C14 fixed sidewall study, in C08 model mm. All new dimensions provisional.

DDR 2019 suggests broken runs of paint with a few exposed heads. Frontlines
03m26s / 03m28s6 and Udayblr 2016 suggest short banded forms beside the outer
instruments. Their colours, sections, supports and exact stations are visual
estimates. Use only existing C08 console swatches, with no legends or motion.
"""


def _base(x):
    # C08 consoles._rail stations, before the old 6 mm face allowance.
    if x <= 3095:
        return 2336 + (3095 - x)*17/317
    if x <= 3310:
        return 2336 - (x - 3095)*19/215
    return 2317 - (x - 3310)*7/117


def _outline(bounds, cut, inset, d):
    u, v, a, b = bounds
    u, v, a, b = u+inset, v-inset, a+inset, b-inset
    c = cut - .55*inset
    return [(u+c, a, d), (v-c, a, d), (v, a+c, d), (v, b-c, d),
            (v-c, b, d), (u+c, b, d), (u, b-c, d), (u, a+c, d)]


def _skin(rail, bounds, height, pocket=None, *, aft=0, fore=0):
    """A rolled edge and, selectively, a shallow pressed recess in one shell."""
    face = rail.space(lambda u, x, d: (u, x, height + .16*u + d))
    _, _, a, b = bounds

    def rim(inset, depth):
        # Where the inboard edge steps across, skew the two lips together.
        return [(u, x + u*(aft if x < (a+b)/2 else fore), d)
                for u, x, d in _outline(bounds, 2, inset, depth)]

    # The retained crown peaks 4 mm above the rail datum. Bury the skirt
    # across that crown and leave the bottom of the pressing above it.
    skirt = [(u, x, -.5 - height - .16*u) for u, x, _ in rim(.4, 0)]
    rings = [skirt, rim(0, -.95), rim(.3, -.28), rim(1, 0)]
    if pocket:
        rings.extend((_outline(pocket, 4, 0, 0), _outline(pocket, 4, .7, -.32),
                      _outline(pocket, 4, 1.2, -1.25), _outline(pocket, 4, 2, -1.6)))
    shape = rail.shape
    start = len(shape.faces)
    face.rows(rings, 'frame', smooth=False)
    # One continuous grain direction across the top and down in the recess.
    # Map by distance so the broad flats don't stretch at the clipped corners.
    corners = len(skirt)
    xs = [x for u, x, d in rings[1]]
    origin, span = min(xs), max(xs)-min(xs)
    cap = len(shape.faces)-1
    for i in range(start+1, cap+1):
        strip = (i-start-1)//corners
        if strip in (0, 5):
            shape.patches[i] = ('panel', None)
        if strip in (1, 2, 4, 5, 6):
            shape.smooth[i] = True
        if strip == 3 or i == cap:
            points = (shape.vertices[j] for j in shape.faces[i])
            shape.uvs[i] = [(.2 + (abs(y)-301)/span, (x-origin)/span) for x, y, z in points]
    return face


def _head(face, u, x, bright=True):
    # A little dark paint around the head, with the slot in the C08 cap UV.
    face.disc(u, x, 0, 3, .68, 'panel', n=12, b=.16)
    face.turn(u, x, [(.1, 2.25), (.62, 2.32), (1, 1.95)],
              'steel' if bright else 'darkmetal', n=12,
              tile='slot' if bright else 'fastener')


def _saddle(rail, u, x, width, kind='panel'):
    # The flared foot sinks into the sloping front skin. The narrower web
    # passes into the underside of the raised band.
    def loop(half, length, d, rake=0):
        bounds = (u-half, u+half, x-length, x+length)
        return [(a, b, z+rake*a) for a, b, z in _outline(bounds, 1.5, 0, d)]

    rail.rows([loop(11, width, 5, .16), loop(11, width, 7, .16),
               loop(10, width-.75, 8, .16), loop(6, width-1, 10),
               loop(6, width-1, 15)], kind, smooth=False)


def _flank(rail, left):
    # Wider pale sleeve on the port side, shorter dark-ended form opposite.
    # Colours change on the same continuous turn, without stacked decals.
    if left:
        u, x, h, r = 2, 3322, 17, 8
        red, pale, cuff, end = 8, 14, 35, 81
    else:
        u, x, h, r = -1, 3337, 16, 7
        red, pale, cuff, end = 13, 18, 26, 65
    _saddle(rail, u, x+cuff+4, 6)
    if left:
        _saddle(rail, u, x+end-6, 5)
    else:
        _saddle(rail, u, x+end-10, 9, 'frame')
    barrel = rail.space(lambda a, b, t: (u+a, x+t, h+b))
    # The third value is the swatch up to the next station.
    profile = [(0, r-1, 'darkmetal'), (.65, r, 'cap'), (2, r, 'rubber'),
               (2.6, r-.45, 'panel'), (red, r-.45, 'red'),
               (pale, r-.45, 'paint'), (cuff-2, r-.45, 'panel'),
               (cuff, r-.45, 'darkmetal'), (cuff+.8, r+1, 'cap'),
               (cuff+7, r+1, 'darkmetal'), (cuff+8, r-.5, 'panel'),
               (end-2, r-.5, 'cap'), (end-1, r-.25, 'cap'), (end, r-1, 'panel')]
    n = 20
    shape = rail.shape
    start = len(shape.faces)+1
    barrel.turn(0, 0, [(t, radius) for t, radius, _ in profile], 'panel', n=n)
    for j, (_, _, kind) in enumerate(profile[:-1]):
        first = start+j*n
        shape.patches[first:first+n] = [(kind, None)]*n


def build(kit):
    """Populate just the two fixed RailInsert objects of a C08 forms.Kit."""
    for side, sign in (('L', 1), ('R', -1)):
        # u increases outboard. Keep the old footprint inside |y| = 301..333.
        rail = kit.part('RailInsert_' + side,
                        lambda u, x, d, s=sign: (x, s*(317+u), _base(x)+d))
        if side == 'L':
            rear = _skin(rail, (-15, 15, 2898, 3094.5), 7, (-3, 10, 2968, 3051))
            _head(rear, -7, 2924, False)
            _head(rear, 6, 3076)
            mid = _skin(rail, (-15, 15, 3095.5, 3228), 6, fore=.46)
            _head(mid, -8, 3142, False)
            joint = _skin(rail, (-13, 15, 3229, 3309.5), 7, aft=.46)
            _head(joint, 7, 3278)
        else:
            rear = _skin(rail, (-14, 15, 2898, 3008), 6, fore=-.33)
            _head(rear, 5, 2983, False)
            joint = _skin(rail, (-15, 15, 3009, 3094.5), 7, aft=-.33)
            _head(joint, -7, 3038)
            mid = _skin(rail, (-15, 15, 3095.5, 3309.5), 7, (-10, 7, 3132, 3247))
            _head(mid, 8, 3113, False)
            _head(mid, -7, 3282)
        nose = _skin(rail, (-15, 15, 3310.5, 3410), 6)
        _head(nose, -9 if side == 'L' else 7, 3319 if side == 'L' else 3326)
        _flank(rail, side == 'L')
