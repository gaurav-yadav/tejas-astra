"""V35 open chute primer. Run from the project root to write the packed data PNG."""

from pathlib import Path

import numpy as np
from PIL import Image


WIDTH, HEIGHT = 768, 1536
OUTPUT = Path(".research/mk1-exterior/art/V35-primer.png")


def bell(offset, radius):
    return np.exp(-.5 * (offset / radius) ** 2)


def leaf(index):
    rng = np.random.default_rng(35071 + index)
    u = (np.arange(WIDTH, dtype=np.float32)[None, :] + .5) / WIDTH
    v = (np.arange(HEIGHT, dtype=np.float32)[:, None] + .5) / HEIGHT

    def noise(cols, rows):
        values = rng.standard_normal((rows, cols), dtype=np.float32)
        field = Image.fromarray(values).resize((WIDTH, HEIGHT), Image.Resampling.BICUBIC)
        return np.asarray(field)

    cloud = noise(5, 9)
    daub = noise(19, 43)
    flake = noise(106, 224)
    tooth = noise(302, 625)
    grain = noise(WIDTH, HEIGHT)

    # Lightly dragged paint, changing direction and breaking up across each face.
    drift = .013 * cloud + .003 * daub
    brush = noise(119, 14)
    sweep = noise(10, 105)
    strokes = brush * bell(cloud, .85) + sweep * bell(cloud - 1, .75)
    field = 4.4 * cloud + 2.6 * daub + 1.8 * strokes + 1.2 * flake

    # Soft zones of handling around the coordinator's geometry.
    window = bell(u - .60 + drift, .239) * bell(v - .332, .107)
    strip = bell(u - .14 + drift, .146) * bell(v - .315, .183)
    webs = bell(v - .68, .125) + bell(v - .14, .069)
    dry = np.clip(.77 * window + strip + webs, 0, 1)
    rub = np.clip(.33 + .3 * daub + .2 * brush + .13 * flake, 0, 1)
    polish = rub * (1 - .82 * dry)

    # f06808 and f06824 show scattered losses just below the upper web.
    # Break the wash into islands, strongest inboard on the left.
    reach = bell(u - (.31 if index == 0 else .22), .325)
    band = bell(v - .558 + .49 * drift, .016)
    broken = np.clip(.39 + .45 * noise(14, 4) + .25 * daub + .22 * sweep, 0, 1)
    wash = band * broken * (.33 + reach) * (1 if index == 0 else .63)
    chips = wash * np.clip(.5 + .48 * noise(37, 181) + .4 * flake + .23 * tooth, 0, 1)

    # Approximate the bowed perimeter only as a broad probability of abrasion.
    rim_u = np.interp(v, [0, .04, .11, .215, .34, .64, .78, .89, .96, 1],
                      [.25, .55, .766, .919, .988, .989, .924, .77, .55, .23])
    rim = bell(u - rim_u + drift, .044)
    scuff = rim * np.clip(.28 + .36 * daub + .24 * flake + .14 * tooth, 0, 1)
    scuff += .5 * strip * rub + .26 * window * rub

    # Sparse flecks in loose groups, with extra tooth near rubbed paint.
    islands = noise(29, 61)
    speck = noise(77, 161) + .32 * islands + .19 * flake + .075 * tooth
    spots = np.clip((speck + .34 * scuff + .37 * wash - 2.43) * 1.7, 0, 1)
    wear = np.clip(chips + .7 * scuff + .19 * webs * rub, 0, 1)
    red = 168 + 1.86 * field + grain - 27 * wash - 57 * wear - 86 * spots
    red -= (12 + 6*noise(3, 6)) * bell(v-.61,.054)
    red -= (14 + 5*daub) * bell(v-.175,.052)
    green = 128 + 6 * noise(8, 16) + 4 * strokes + 3 * flake + 2 * tooth
    green += 5 * dry - 13 * polish + 18 * wear + 9 * spots
    blue = 128 + 1.6 * tooth + .85 * grain + .9 * strokes - 12 * wear - 9 * spots

    # Keep a few neutral texels where an outboard edge meets the next inboard margin.
    fade = np.clip(np.minimum(u / .022, (1 - u) / .009), 0, 1)
    data = np.stack((red, green, blue), axis=-1)
    neutral = np.array([168, 128, 128], dtype=np.float32)
    data = neutral + fade[..., None] * (data - neutral)
    return np.rint(data).clip(0, 255).astype(np.uint8)


if __name__ == "__main__":
    atlas = np.concatenate((leaf(0), leaf(1)), axis=1)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(atlas[::-1]).save(OUTPUT)
