"""V59 · V8 lower moving skins, shared left/right projection.

Local Mk1-fZs1dI_lHNo f20535 shows broken, elongated reflections on the
outer skin. They are quieter in f20533 and 0521. Wipe positions and
strengths are artistic estimates. Keep the main change in roughness.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image


# V8_WingSkin underside loops sampled from the saved UV layer in
# V58. Both ends use absolute span in the aircraft frame. The original
# hinge rotation in the local mesh is already in these coordinates.
# Span and width in the art sheet at each change of taper.
INNER = (
    (.956, .981), (1.024, .977123), (1.102, .972678), (1.180, .968232),
    (1.272, .962989), (1.364, .957745), (1.456, .952501), (1.548, .947256),
    (1.64, .942013), (1.783, .933861), (1.918, .926166), (2.064, .917843),
    (2.156, .9126),
)
OUTER = (
    (2.162, .912258), (2.416, .897780), (2.7, .881593), (3.039, .862268),
    (3.362, .843857), (3.724, .820635), (3.98, .821526), (4.028, .811485),
    (4.076, .801443), (4.099, .796632),
)


def fade(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def finish_panel(atlas, stations, seed, strength):
    ys, widths = np.transpose(stations)
    scale = atlas.shape[1] / 2.16
    rows = slice(int((ys[0] + .14) * scale), int((ys[-1] + .14) * scale) + 1)
    cols = slice(int(1.121 * scale), int((1.121 + widths.max()) * scale) + 1)
    panel = atlas[rows, cols]
    height, width = panel.shape[:2]
    x = (cols.start + np.arange(width) + .5) / scale - 1.121
    span = (rows.start + np.arange(height)[:, None] + .5) / scale - .14

    aft = np.interp(span, ys, widths) - x
    margin = np.minimum(np.minimum(span - ys[0], ys[-1] - span), np.minimum(x - .04, aft))
    weight = fade((margin - .006) / .048)

    # Protect the raised, dark and very light marks.
    red, green, blue = panel.astype(np.float32).transpose(2, 0, 1)
    weight *= fade((12 - abs(red - 168)) / 4)
    weight *= fade((21 - abs(green - 128)) / 6)
    weight *= fade((4 - abs(blue - 128)) / 2)

    rng = np.random.default_rng(seed)

    def field(across, along):
        samples = rng.standard_normal((along, across), dtype=np.float32)
        cloud = Image.fromarray(samples).resize((width, height), Image.Resampling.BICUBIC)
        return np.asarray(cloud)

    # Sweep roughly parallel to the trailing edge. Bend and interrupt the
    # strokes so a grazing reflection breaks up before it spans the panel.
    reach = ys[-1] - ys[0]
    drift = .018 * field(4, 5) + .005 * field(10, 15)
    distance = aft + drift
    broad = field(7, round(reach / .31))
    wipes = field(14, round(reach / .346))
    fine = field(36, round(reach / .134))
    # Sample each row at the warped distance back from the local rim.
    index = np.clip(distance * scale, 0, width - 1)
    left = index.astype(np.intp)
    right = np.minimum(left + 1, width - 1)
    row = np.arange(height)[:, None]

    def sweep(values):
        return values[row, left] + (index - left) * (values[row, right] - values[row, left])

    streaks = 5.1 * sweep(wipes) + 1.95 * sweep(fine)
    flecks = field(21, round(reach / .057)) + .26 * field(35, round(reach / .037))
    polish = fade((flecks + .35 * broad - .65) / 1.35)
    change = -1.4 + 5.6 * broad + streaks - 4.6 * polish
    delta = np.rint(weight * strength * np.clip(change, -18, 13))
    panel[:, :, 1] = np.clip(green + delta, 0, 255).astype(np.uint8)
    # Barely visible wipe traces away from direct reflection. Keep
    # the V8 bright-point threshold clear, even at partially masked edges.
    strength = strength * weight
    scuff = np.clip(-.46 * streaks + 2.75 * broad + 1.55 * polish, -5.8, 7.3)
    gentle = np.minimum(np.rint(strength * scuff), np.maximum(0., 186 - red))
    panel[:, :, 0] = np.clip(red + gentle, 0, 255).astype(np.uint8)


def paint(directory):
    with Image.open(directory / "V8-rear-wing.png") as source:
        if source.mode != "RGB" or source.size != (1280, 2560):
            raise ValueError("Expected the V8 1280 × 2560 RGB atlas")
        atlas = np.array(source)
    finish_panel(atlas, INNER, seed=5901, strength=.63)
    finish_panel(atlas, OUTER, seed=5902, strength=1.0)
    Image.fromarray(atlas).save(directory / "V59-trailing.png", compress_level=7)


if __name__ == "__main__":
    paint(Path(sys.argv[1]))
