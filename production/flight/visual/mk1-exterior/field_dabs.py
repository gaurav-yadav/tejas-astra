"""V73 fixed upper wing strip. Run with Python -B field_dabs.py DIRECTORY.

0104 and f02530 suggest broken pale rims and short polished patches.
MoD LA-5018 supports darker joins. Wear placement and strength are inferred.
"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image


def fade(t):
    t = np.clip(t, 0, 1)
    return t*t*(3 - 2*t)


def bell(t):
    return np.exp(-t*t)


def noise(x, y, nx, ny, seed):
    rng = np.random.default_rng(seed)
    grid = rng.standard_normal((ny, nx), dtype=np.float32)
    return np.asarray(Image.fromarray(grid).resize((x.size, y.size), Image.Resampling.BICUBIC))


def dabs(src, x, y, side):
    assert side == 0  # One shared relief sheet
    # Find the existing cups by their clustered dark cores. A narrow
    # antialiased seam alone does not fill the five-pixel window.
    value, _, height = src.transpose(2, 0, 1)
    core = (value < 114) & (height < 85)
    windows = np.lib.stride_tricks.sliding_window_view
    count = windows(np.pad(core, 2), (5, 5)).sum(axis=(-2, -1))
    rim = fade((count - 2)/4) * (1 - .88*core)
    edge = windows(np.pad(value < 158, 1), (3, 3)).max(axis=(-2, -1))
    edge = edge * (value >= 158) * (1 - rim)
    patches = noise(x, y, 18, 7, 7301)
    grain = noise(x, y, 226, 56, 7302)
    catch = fade(.46 + .36*patches + .24*grain)
    pale = rim*(.31 + .69*catch)
    lip = edge*catch
    # Keep the original relief, with a little extra separation at the rim.
    # A little bare paint along the red line. The worn edge catches
    # light from one side only and stops at the existing joins.
    rule = np.interp(x, [-3.72,-2.35,-1.08,.05], [1.054,1.099,1.139,1.183])
    bite = np.zeros_like(rim)
    for i, centre in enumerate([-.879,-1.201,-1.248,-1.617,-1.641,-2.119,
                               -2.471,-2.523,-2.81,-2.994,-3.15]):
        dx = x - centre
        dy = y - rule + (.006 if i % 3 else -.005)
        bite += bell(dx/(.0043+.002*(i%3))) * bell(dy/.0027)
    scuff = bite*fade(.62+.27*grain)
    return np.stack((74*pale + 21*lip + 68*scuff,
                     -70*pale - 36*lip - 53*scuff,
                     16*pale - 12*scuff), axis=-1)


def wash(_src, x, y, side):
    # V15 rule and body-side join in atlas space, from upper_field and
    # upper_graphics. Only the satin response and local tone vary here.
    rule = np.interp(x, [-3.72, -2.35, -1.08, .05], [1.054, 1.099, 1.139, 1.183])
    seam = np.interp(x, [-3.64, -2.939, -1.824, -.742], [.932, .951, .965, 1.013])
    drift = noise(x, y, 17, 6, 7310 + side)
    drag = noise(x, y, 51, 39, 7320 + side)
    fleck = noise(x, y, 369, 95, 7330 + side)
    broken = fade(.42 + .32*drift + .28*drag + .17*fleck)
    polish = bell((y - rule)/.006) * broken
    dust = bell((y - seam + .003*drag)/.015) * (.19 + .81*broken)

    # Short oblique wipes on either side of the rule. Leave quiet gaps
    # between the rubbed areas and keep the outer cover clear.
    rub = np.zeros_like(broken)
    for cx, cy, length, width, slope in (
        (-.94, 1.055, .16, .026, .012),
        (-1.33, 1.266, .18, .032, -.021),
        (-1.89, 1.156, .13, .016, .013),
        (-2.36, .993, .21, .037, .009),
        (-2.73, 1.239, .14, .021, -.022),
        (-3.06, 1.095, .19, .023, .014),
    ):
        t = (x - cx)/length
        rub += bell(t)*bell((y - cy - slope*t + .006*drag)/width)
    rub *= fade(.58 + .28*drag + .21*fleck + .24*drift)
    # A warmer tide at the ends of the panels, strongest by the
    # inboard seam. Deliberately avoid a border round every cover.
    tide = np.zeros_like(rub)
    for u,v,h,w in ((-.917,.978,.183,.055),(-1.76,1.002,.163,.031),
                    (-2.391,1.102,.142,.029),(-2.842,.996,.159,.072),
                    (-3.159,1.198,.173,.065)):
        tide += bell((x-u+.016*drag)/h)*bell((y-v+.009*fleck)/w)
    tide *= fade(.41+.32*drag+.19*drift+.25*fleck)
    return np.stack((18*polish + 19*rub - 21*dust - 28*tide,
                     -45*polish - 53*rub + 34*dust + 48*tide,
                     4*polish + 7*rub + 33*dust + 53*tide), axis=-1)


def red(src, x, y, side):
    # Retain registration and thickness. Only a few short stretches
    # lose saturation. Keep the number and the original cover mask.
    rule = np.interp(x, [-3.72,-2.35,-1.08,.05], [1.054,1.099,1.139,1.183])
    loss = np.zeros_like(x)
    for i,c in enumerate([-1.20,-1.448,-1.625,-2.119,-2.49,-2.81,-3.155]):
        loss += (.34+.27*(i%2))*bell((x-c)/(.037+.018*(i%3)))
    patch = noise(x, y, 96, 58, 7341+side)
    freckles = noise(x, y, 700, 130, 7351+side)
    faded = fade(.52+.26*patch+.26*freckles)
    scale = (.046+.37*loss)*faded*bell((y-rule)/.009)
    z = np.zeros_like(scale)
    return np.stack((-scale*src[:,:,0], z, z), axis=-1)


def retouch(directory, source, output, size, sides, paint):
    with Image.open(directory / source) as image:
        if image.mode != 'RGB' or image.size != size:
            raise ValueError(f'Unexpected V15 master: {source}')
        pixels = np.array(image)
    width, height = size
    rows = height // sides
    # V15 pixel centres. Detail is shared, colour stacks L above R.
    x = -4.18 + (np.arange(width) + .5)*6.976/width
    y = .63 + (np.arange(rows) + .5)*3.52/rows
    cols = slice(*np.searchsorted(x, [-3.30, -.70]))
    band = slice(*np.searchsorted(y, [.82, 1.55]))
    x = x[None, cols]
    y = y[band, None]
    mask = fade((x + 3.30)/.09)*fade((-.70 - x)/.07)
    mask = mask*fade((y - .82)/.06)*fade((1.55 - y)/.085)
    for side in range(sides):
        strip = pixels[side*rows:(side+1)*rows][band, cols]
        delta = paint(strip, x, y, side)
        strip[:] = np.clip(np.rint(strip + mask[..., None]*delta), 0, 255)
    Image.fromarray(pixels).save(directory / output)


if __name__ == '__main__':
    directory = Path(sys.argv[1])
    retouch(directory, 'V15-wing-detail.png', 'V73-dabs.png', (4096, 2048), 1, dabs)
    retouch(directory, 'V15-wing-colour.png', 'V73-wash.png', (1664, 1664), 2, wash)
    retouch(directory, 'V15-wing-register.png', 'V73-fade.png', (4096, 4096), 2, red)
