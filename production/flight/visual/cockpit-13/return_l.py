"""C13 left console, in C08 model millimetres.

DDR 2019 and Udayblr 2016 suggest a short return below the outer display.
The rake, corner cuts and recess depth are provisional. All markings and
control shapes come from the existing C08 left bank.
"""
from math import cos, radians, sin

from consoles import _dial, _group, _key, _label, _plate


def _height(x):
    return 2272 + (x - 3290) * .065


def _cheek(deck):
    # A smaller, outboard copy of the complete upper group leaves the lower
    # display fixing in view. The low edge starts just ahead of LIGHT.
    angle, scale = radians(22), .81
    c, s = cos(angle), sin(angle)
    half_length = 21.1
    floor = -.96

    def inclined(u, v, d):
        # Subtract the deck pitch so the face keeps its own rake.
        run = v + half_length
        x = 3334 + scale*(c*run - s*d)
        z = 2275.7 + scale*(s*run + c*d)
        return scale*u - 3, x, z - _height(x)

    def loop(w, h, toe, inner, outer, depth):
        # Clip more from the high inboard corner under the display ledge.
        outline = [(-w+toe, -h), (w-toe, -h), (w, -h+toe), (w, h-inner),
                   (w-inner, h), (-w+outer, h), (-w, h-outer), (-w, -h+toe)]
        return [inclined(u, v, depth) for u, v in outline]

    # One closed shell from the buried skirt over the crown and back down
    # inside the lip. Leave the original forward fixings on the flat deck.
    shoulder = loop(32.2, half_length, 1.9, 4.8, 2.8, 0)
    seat = -.42  # Inside the plate, above the underlying C09 trim.
    skirt = []
    for u, x, d in shoulder:
        # Fan the visible side into the deck and keep the outer wall straight.
        drop = d - seat
        flare = .62*drop if u > 0 else 0
        skirt.append((u + flare, x + .185*drop, seat))
    deck.rows([skirt, shoulder,
               loop(31.7, 20.65, 1.6, 4.5, 2.5, .42),
               loop(28.45, 20.27, 1.45, 1.65, 1.45, .42),
               loop(28.05, 19.93, 1.24, 1.34, 1.24, .13),
               loop(27.94, 19.82, 1.15, 1.25, 1.15, floor)],
              'frame', smooth=False)

    # Keep the C08 plate origin for identical local UVs on the insert.
    bed = deck.space(lambda u, v, d: inclined(u, v - 11.5, d + floor))
    display = _group(bed, 0, 11.5, 55, 39, 'DISPLAY')
    for v, names in ((3.8, ('L', 'C', 'R')), (-10.5, ('DAY', 'DIM', 'TEST'))):
        for u, name in zip((-17, 0, 17), names):
            _key(display, u, v, name, name == 'C', 14, 10.2)


def build(kit):
    """Build only the fixed left panel. Retain the flat C08 throttle end."""
    deck = kit.part('SidePanel_L', lambda u, x, d: (x, 227 - u, _height(x) + d))
    deck.box(0, 3332, -6.1, 73.6, 90, 5.4, 'paint', 1.6, .6, 2)
    front = _plate(deck, 0, 3342.5, 72, 68)
    deck.box(18.5, 3267, -6, 35, 37, 5.75, 'paint', 2, .46, 2)
    blank = _plate(deck, 18.5, 3267, 33, 35)
    blank.box(0, 0, .14, 21, 21, .58, 'panel', 1.8, .23, 2)
    cover = _plate(deck, 0, 3295, 72, 14)
    cover.box(0, 0, .22, 48, 8, .8, 'black', 1, .18, 1, tile='groove')

    _cheek(deck)
    light = _group(front, 0, -20, 55, 22, 'LIGHT')
    for u, name, angle in ((-14, 'PANEL', 14), (14, 'MAP', -31)):
        _dial(light, u, -.3, angle, 7)
        _label(light, u, -8.8, name, 13)
