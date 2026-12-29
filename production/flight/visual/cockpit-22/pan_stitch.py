"""C22 / V88 optional pan study, applied once to the V86 (also V87) C09 core.

DDR-2019-cockpit.jpg suggests two dark inserts and a fine sewn turn just
forward of them. Placement of the turn and its continuation under the loose
webbing are provisional. No photographic pixels enter the cloth.
"""

import numpy as np


def _ease(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def _streaks(field):
    """Isolate crosswise ridges shared by several adjacent warp threads."""
    # C17 already backed out most of C15's 5.75 px carrier. Measure what
    # remains in the input. The two box filters leave slow dye drift alone.
    def average(values, axis):
        return sum(np.roll(values, i, axis) for i in range(-3, 4)) / 7

    row = average(field, 1)
    return row - average(row, 0)


def adjust(colour, surface):
    """Return fresh RGB uint8 dye and height/roughness/metal tiles in PNG order."""
    colour, surface = np.asarray(colour), np.asarray(surface)
    if any(t.shape != (576, 896, 3) or t.dtype != np.uint8 for t in (colour, surface)):
        raise ValueError('Expected two unpadded 896 x 576 RGB byte tiles')

    # C09 upholstery._section wraps the underside. Only central U crosses
    # the crown towards +Y. V runs forward (+X), so PNG rows increase aft.
    # C12/C15 retain the chart. Use the same texel centres as lower_nap
    # and twill. The filter's three-pixel wrap stays in the unused margin.
    zone = np.s_[86:386, 340:556]
    y, x = np.ogrid[zone]
    a = ((x.astype('f') + .5) / 896 - .5) * 1104
    b = (1 - (y.astype('f') + .5) / 576 - .572) * 493
    side = abs(a)
    flank = abs(side - 74) - 13.5
    end = abs(b + 36) - 34
    panel = np.maximum(flank, end)

    # Stay inside the cords and clear of the centre run, front roll breaks
    # and both stitch beds. Leave the parent yarns between the long ridges.
    cloth = (1 - _ease(side, 106, 125)) * _ease(b, -111, -87) * (1 - _ease(b, 112, 129))
    cloth *= 1 - (1 - _ease(side, 4, 9)) * (1 - _ease(b, 11, 19))
    cloth *= 1 - (1 - _ease(abs(side - 85.5), 11, 17)) * _ease(b, 60, 70)
    cloth *= _ease(panel, 5.5, 10)
    dye = colour[zone].mean(axis=2, dtype='f')
    height, rough = surface[zone][..., :2].astype('f').transpose(2, 0, 1)
    tone = -.52 * cloth * _streaks(dye)
    relief = -.46 * cloth * _streaks(height)
    matte = -.36 * cloth * _streaks(rough)

    # The inserts are centred at (387.44, 288.09) and (507.56, 288.09)
    # in zero-based core pixels. Tighten the pale edges of each stitch bed
    # and lift only raised yarn at the original C10 phase.
    run = np.where(flank > end, b, a)
    dash = np.clip(.56 + .77 * np.cos(1.43 * run), 0, 1)
    yarn = dash * np.exp(-.5 * (panel / 1.19)**2) * _ease(height, 127, 148)
    tone -= 5 * _ease(-panel, 3, 5)
    tone -= 3 * _ease(abs(panel), .8, 2.5) * (1 - _ease(abs(panel), 3, 5))
    tone += 4 * yarn
    relief += 4 * yarn

    # One shallow turn in front of the inserts. Distance is normal to
    # each segment, stitch pitch follows its length around both corners.
    # No second welt or extrapolation out to the modelled side bindings.
    reach = side - 76
    length = np.hypot(1., .90)
    distance = np.maximum(b - 18, (b - 18 + .90 * reach) / length)
    along = side + np.maximum(reach, 0) * (length - 1)
    fade = 1 - _ease(side, 105, 124)
    thread = fade * np.exp(-.5 * (distance / .8)**2)
    thread *= np.clip(.56 + .77 * np.cos(1.43 * along), 0, 1)
    tone += 10 * thread
    relief += 15 * thread - 7 * fade * np.exp(-.5 * (distance / 1.75)**2)
    matte -= 6 * thread

    # Shift RGB equally and retain the surface's four-level increments.
    # Copy metal and all unrelated pixels verbatim.
    result, finish = colour.copy(), surface.copy()
    offset = np.clip(np.rint(tone), -7, 10).astype(np.int16)
    result[zone] = np.clip(colour[zone] + offset[..., None], 0, 255)
    for i, delta in enumerate((relief, matte)):
        shift = 4 * np.clip(np.rint(delta / 4), -2, 2)
        finish[zone + (i,)] = np.clip(surface[zone + (i,)] + shift, 0, 255)
    return result, finish
