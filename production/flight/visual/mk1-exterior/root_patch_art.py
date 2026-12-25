"""V44 upper root paint. Original, provisional strokes in frame-one root space.

0771 and f18506 suggest paired outer rows and a broken inner subdivision.
AW_00-34 suggests a shorter, less legible right field. 0108 loses much of
the pattern in reflection. Counts and individual pin locations are art choices.
"""

from pathlib import Path

import numpy as np
from PIL import Image


OUTPUT = Path(".research/mk1-exterior/art/V44-root.png")
NEUTRAL = (148, 128, 128)
SCALE = 1280

# Each run gives endpoints and relative paint strength at successive points.
# The closest rows stop short of the shoulder return. Leave the outer rule clear.
LEFT = (
    ((.766, 1.006), (1.345, 1.006), (.68, .95, .88, .5, .42, .64, .39, .53, .33, .52, .48, .36, .26)),
    ((.748, 1.032), (.748, 1.177), (.58, .42, .62, .38, .76)),
    ((.807, 1.034), (.807, 1.153), (.82, .56, .43, .91)),
    ((1.002, 1.027), (1.002, 1.123), (.36, .26, .52, .27)),
    ((1.193, 1.071), (1.193, 1.126), (.38, .48, .46)),
    ((1.364, .960), (1.364, 1.174), (.29, .35, .47, .42, .56, .44, .52)),
    ((.845, .963), (.989, .963), (.25, .42, .86, .39, .46)),
    ((1.059, .963), (1.189, .963), (.49, .34, .41, .36)),
    ((.851, 1.139), (1.329, 1.139), (.52, .47, .74, 1., .56, .48, .32, .53, .43, .51, .39, .48)),
    ((.784, 1.181), (.902, 1.181), (.82, .76, .4, .54)),
    ((.987, 1.181), (1.162, 1.181), (.38, .55, .69, .48, .65)),
    ((1.243, 1.181), (1.334, 1.181), (.38, .46, .52)),
)

RIGHT = (
    ((.769, 1.019), (.922, 1.019), (.82, .39, .46, .54, .39, .41)),
    ((.959, 1.019), (1.094, 1.019), (.72, .49, .36, .58)),
    ((.754, 1.052), (.754, 1.173), (.53, .41, .37, .69)),
    ((.953, 1.048), (.953, 1.161), (.6, .55, .49, .42)),
    ((1.099, 1.066), (1.099, 1.173), (.51, .45, .35, .42)),
    ((1.301, 1.079), (1.301, 1.174), (.27, .36, .31, .39)),
    ((1.138, 1.037), (1.285, 1.037), (.42, .28, .49, .36, .54)),
    ((.797, 1.145), (.927, 1.145), (.51, .55, .47, .75, .44)),
    ((.802, 1.178), (1.273, 1.178), (.56, .48, .31, .34, .48, .33, .42, .51, .29, .46, .4, .31)),
)


def field(right):
    rng = np.random.default_rng(4402 if right else 4401)
    x = .112 + (np.arange(704, 1664) + .5) / SCALE
    y = .620 + (np.arange(384, 760)[:, None] + .5) / SCALE
    shape = (len(y), len(x))

    def grain(width, height):
        values = rng.standard_normal((height, width)).astype(np.float32)
        return np.asarray(Image.fromarray(values).resize(shape[::-1], Image.Resampling.BICUBIC))

    # A little polish in the centre, with finer streaking along the outer row.
    cloud = grain(10, 7)
    scuff = grain(32, 45)
    tooth = grain(330, 140)
    centre = .937 if right else 1.055
    wash = np.exp(-((x - centre) / .244)**2 - ((y - 1.088) / .084)**2)
    wash *= np.clip(.68 + .24 * cloud + .14 * scuff + .07 * tooth, 0, 1.3)
    fade = np.clip((y - .976) / .037, 0, 1) * np.clip((1.193 - y) / .035, 0, 1)
    wash *= fade

    distance = np.full(shape, np.inf)

    def stroke(x0, y0, x1, y1):
        # Axis-aligned spans with rounded stops. Union before shading corners.
        dx = np.maximum(np.maximum(x0 - x, x - x1), 0)
        dy = np.maximum(np.maximum(y0 - y, y - y1), 0)
        np.minimum(distance, dx**2 + dy**2, out=distance)

    if right:
        stroke(.754, 1.019, 1.099, 1.019)
        stroke(1.099, 1.019, 1.099, 1.045)
        stroke(1.099, 1.045, 1.301, 1.045)
        stroke(.953, 1.019, .953, 1.145)
        stroke(.754, 1.145, .953, 1.145)
        front, back, start = .754, 1.301, 1.019
    else:
        stroke(.748, 1.006, 1.364, 1.006)
        stroke(.807, 1.006, .807, 1.139)
        stroke(1.002, 1.006, 1.002, 1.139)
        stroke(.807, 1.139, 1.364, 1.139)
        stroke(.748, 1.151, .807, 1.151)
        front, back, start = .748, 1.364, 1.006
    stroke(front, start, front, 1.181)
    stroke(front, 1.181, back, 1.181)
    stroke(back, 1.045 if right else .955, back, 1.181)
    strength = np.clip(.20 + .126 * cloud + .15 * scuff + .081 * tooth, .015, .43)
    seam = np.exp(-distance / .00197**2) * strength
    lip = np.exp(-distance / .0043**2) * strength

    # Restrict radial evaluations to each impression's small neighbourhood.
    pins = np.zeros(shape)
    glint = np.zeros(shape)
    lands = np.zeros(shape)
    centres = np.zeros(shape)
    flecks = np.zeros(shape)
    wear = np.random.default_rng(4428 if right else 4426)
    for start_xy, end_xy, weights in RIGHT if right else LEFT:
        for (px, py), weight in zip(np.linspace(start_xy, end_xy, len(weights)), weights):
            px, py = np.array([px, py]) + rng.uniform(-.0013, .0013, 2)
            radius = rng.uniform(.00277, .00422)
            weight *= .28 if wear.random() < .218 else .94
            cols = slice(*x.searchsorted([px - .014, px + .014]))
            rows = slice(*y[:, 0].searchsorted([py - .014, py + .014]))
            r2 = ((x[cols] - px)**2 + (y[rows] - py)**2) / radius**2
            # A narrow rubbed crescent around a pressed centre. The
            # brightest fragments vary by row and with the local grain.
            radial = np.sqrt(r2)
            angle = np.arctan2(y[rows] - py, x[cols] - px)
            band = np.exp(-((radial - .705) / .24)**2)
            glint[rows, cols] += weight * band * np.sin(angle + 37 * px + 12 * py)
            lands[rows, cols] += weight * np.exp(-((radial - 1.04) / .18)**2)
            pins[rows, cols] += weight * np.clip((1.08 - r2) * 2., 0., 1.)
            centres[rows, cols] += weight * np.exp(-r2 * 6)

            # Partial, irregular crescents of wear. The areas burnished
            # by contact catch light unevenly against the grey paint.
            if wear.random() < .63:
                phi = wear.uniform(-np.pi, np.pi)
                arc = np.maximum(np.cos(angle - phi), 0)**3.7
                flecks[rows, cols] += (weight + .38) * arc * np.exp(
                    -((radial - 1.21 + .08 * tooth[rows, cols]) / .36)**2)
    pins *= np.clip(1 + .137 * tooth, .61, 1.34)
    tone = 5 * wash + 12 * lip - 38 * seam + 99 * pins - 26 * centres + 93 * glint - 26 * lands
    tone += 113 * flecks + 2.1 * wash * tooth
    roughness = -18 * wash - 6 * lip + 18 * seam - 45 * pins + 18 * centres - 18 * glint - 38 * flecks
    height = -3 * wash + 9 * lip - 56 * seam + 12 * pins - 54 * centres - 17 * lands + 18 * flecks
    response = np.stack((tone, roughness, height), axis=-1)
    gain = .939 if right else 1.
    return np.clip(np.rint(NEUTRAL + gain * response), 0, 255).astype(np.uint8)


def sheet():
    canvas = Image.new("RGB", (2048, 2048), NEUTRAL)
    for offset, right in ((0, False), (1024, True)):
        canvas.paste(Image.fromarray(field(right)), (704, 384 + offset))
    return canvas


if __name__ == "__main__":
    sheet().save(OUTPUT)
