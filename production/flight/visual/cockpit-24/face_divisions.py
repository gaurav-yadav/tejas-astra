"""V89 study of the two flat graphite plates on SidePanel_R.

DDR 2019 suggests short, staggered divisions and narrow dark returns. Udayblr
2016 shows the break below the raised bank but obscures much of this area.
The shoulders, depths and spacing are provisional artwork in C08 model mm.
The dark floors sit below their lips and just above the uncut original face.
Check the thin catches at a grazing angle and the LOCAL outline at night.
"""


def _bands(part, rings, finishes):
    """Keep each fold in one closed loft, using only unmarked C08 swatches."""
    patches = [(kind, None) for kind in finishes]
    if len(patches) != (len(rings) - 1) * len(rings[0]):
        raise ValueError('One swatch per wall required')
    part.rows(rings, 'black', smooth=False)
    first = part.shape.solids[-1][2] + 1
    part.shape.patches[first:first + len(patches)] = patches


def _recess(part, u, start, rise, flare):
    # The wider outboard edge follows the key field, then steps in before
    # the two screw heads. The inboard edge has only a narrow flat to fill.
    def ring(inset, height, ledge=0):
        w = 12.10 - inset
        a, b = start + inset, 25.02 - inset
        # Shrink the diagonal too. A constant flare would leave consecutive
        # corners sliding along the same line at the top of the lip.
        step = flare - .86 * inset if flare else 0
        left, right = -w - step, w - ledge
        outline = [(left + .54, a), (right - .54, a), (right, a + .54),
                   (right, b - .82), (right - .82, b), (-w + .82, b), (-w, b - .82)]
        if flare:
            outline.extend(((-w, a + .93 + step), (left, a + .93)))
        outline.append((left, a + .54))
        return [(u + x, y, height) for x, y in outline]

    # Roll back into a low matte bed. Keep the outer bevel narrower than
    # the shadow on the inside of the lip.
    rings = [ring(0, -.21), ring(0, .22), ring(.18, rise - .13),
             ring(.36, rise), ring(.62, rise), ring(1.02, .37), ring(1.22, .28)]
    bands = ['black', 'panel', 'frame', 'cap', 'black', 'rubber']
    if flare:
        # Let the deeper return above LOCAL widen at the outboard end only.
        rings.extend((ring(1.46, .28, 1.48), ring(1.67, .16, 1.78)))
        bands.extend(('panel', 'black'))
    _bands(part, rings, (kind for kind in bands for _ in rings[0]))


def _fold(part, centre, lo, hi, width, rise, across=False):
    # A single off-centre crest and a wider, dark landing. Turn down both
    # ends so the catch dies away before the neighbouring screw or legend.
    profile = ((-.50, -.24), (.50, -.24), (.50, .32 * rise), (.32, .86 * rise),
               (.18, rise), (-.02, rise), (-.18, .45 * rise), (-.42, .45 * rise),
               (-.50, .26 * rise))
    section = part.space(lambda s, h, t: (t, centre + s, h) if across
                         else (centre + s, t, h))
    rings = [[(s * width * k, h * k, t) for s, h in profile]
             for t, k in ((lo, .56), (lo + .84, 1), (hi - .84, 1), (hi, .56))]
    crest = ('cap', 'panel', 'black') if across else ('frame', 'cap', 'panel')
    band = ('black', 'black', 'panel', *crest, 'black', 'black', 'black')
    _bands(section, rings, band * (len(rings) - 1))


def apply(controls):
    """Append fixed relief once to the unchanged V87/V88 right plate group."""
    from forms import Part

    shape = controls.parts['SidePanel_R']
    if len(shape.solids) != 63:
        raise ValueError('Expected the original V87/V88 right console')
    for index, label in ((18, 'INTEGRAL'), (36, 'LOCAL')):
        _, _, first, count = shape.solids[index]
        if shape.patches[first + count - 1] != ('black', 'group:' + label):
            raise ValueError('Unexpected right plate at ' + label)

    # Positive u runs outboard, v forward. Follow the C13 rake exactly.
    face = Part(shape, lambda u, v, h: (3276 + v, -227 - u, 2272 + .065 * (v - 14) + h))
    _recess(face, -18.5, 20.00, .66, 0)
    _recess(face, 18.5, 16.56, 1.04, 1.68)

    # The narrow inboard flange and the returns aft of the two faces stop
    # inside the original plate bevels. Leave the pale centre line exposed.
    _fold(face, -34.56, -20.48, 20.48, 1.36, .73)
    _fold(face, -22.63, -30.62, -6.38, 4.38, .67, across=True)
    _fold(face, -23.32, 6.38, 30.62, 3.12, .55, across=True)

    # Break the flat below the key row. The short leg separates the two
    # existing lower forms without crossing the low printed tabs.
    _fold(face, -2.76, 2.81, 34.25, .91, .48, across=True)
    _fold(face, 17.74, -21.35, -3.57, 1.56, .84)
    _fold(face, 33.84, -20.42, -3.58, 2.13, .71)
