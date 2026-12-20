"""H01 rear metal study. Original procedural material data for twenty petals.

RGB is non-colour data: value, local roughness and warm tint strength.
Blender UV origin is bottom left. U runs from the tail to the forward edge;
petal i occupies i/20 <= V < (i+1)/20. All patterns are artist estimates.
"""


def generate():
    """Return a deterministic 1536 x 4096 RGB Pillow image."""
    import numpy as np
    from PIL import Image

    width, height = 1536, 4096
    rng = np.random.default_rng(451901)
    atlas = np.empty((height, width, 3), dtype=np.uint8)
    u = (np.arange(width, dtype=np.float32)[None, :] + 0.5) / width
    # Assign each texel by its centre. The 204.8-texel strips round to 204
    # or 205 rows without cumulative drift or a gap at either end.
    edges = np.rint(np.linspace(0, height, 21)).astype(int)

    # Different surface histories, distributed without a repeating sequence.
    tones = rng.permutation(np.array([
        .43, .45, .46, .48, .49, .50, .51, .51, .53, .54,
        .55, .56, .57, .58, .59, .60, .61, .62, .64, .65,
    ], dtype=np.float32))
    warmth = rng.permutation(np.array([
        0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
        0, .14, .20, .27, .36, .44, .52, .58, .68, .78,
    ], dtype=np.float32))

    def smooth(t):
        t = np.clip(t, 0, 1)
        return t * t * (3 - 2 * t)

    for i in range(20):
        top = height - edges[i + 1]
        bottom = height - edges[i]
        rows = bottom - top
        v = ((height - np.arange(top, bottom, dtype=np.float32) - .5)
             * 20 / height - i)[:, None]

        def noise(cols, bands):
            """Soft random field, with independently chosen longitudinal scale."""
            samples = rng.standard_normal((bands, cols), dtype=np.float32)
            samples = np.clip(samples, -2.4, 2.4)
            return np.asarray(Image.fromarray(samples).resize(
                (width, rows), Image.Resampling.BICUBIC))

        broad = .65 * noise(5, 3) + .35 * noise(10, 5)
        local = .65 * noise(17, 8) + .35 * noise(34, 17)
        texture = noise(58, 38)
        value = tones[i] + rng.uniform(.027, .052) * broad + .016 * local
        rough = (.50 + rng.uniform(-.075, .075) + .078 * noise(6, 4)
                 + .044 * broad + .033 * local + .013 * texture)

        # Broad, irregular changes of finish. The soft lobes break up along
        # their perimeter. Some areas are duller and others more silvery.
        def patch(cx, cy, sx, sy):
            distance = ((u - cx + .026 * local) / sx) ** 2
            distance = distance + ((v - cy + .075 * broad) / sy) ** 2
            return smooth((np.exp(-distance) + .12 * local - .14) / .76)

        for j in range(rng.integers(1, 4)):
            area = patch(rng.uniform(.02, .98), rng.uniform(.06, .94),
                         rng.uniform(.11, .29), rng.uniform(.22, .57))
            change = rng.choice([-1., 1.]) * rng.uniform(.045, .115)
            value += change * area
            rough += (-.72 * change + rng.uniform(-.035, .04)) * area

        oxide = np.zeros((rows, width), dtype=np.float32)
        if warmth[i] > 0:
            # Isolated, feathered warm patches, including occasional aft
            # traces. No common circumferential discolouration band.
            for j in range(rng.integers(1, 3)):
                area = patch(rng.uniform(.04, .90), rng.uniform(.12, .88),
                             rng.uniform(.105, .27), rng.uniform(.25, .55))
                oxide = np.maximum(oxide, warmth[i] * area)
            value -= .055 * oxide
            rough += .12 * oxide

        # Broken longitudinal streaks soften into the surrounding metal and
        # disappear toward the panel edges, with no dark border painted in.
        edge_fade = (smooth(u / .11) * smooth((1 - u) / .10)
                     * smooth(v / .15) * smooth((1 - v) / .15))
        streak = .69 * noise(7, 23) + .31 * noise(24, 52)
        streak = smooth((streak - .16) / 1.1)
        streak *= edge_fade * smooth(.58 + .63 * noise(12, 7))
        value -= rng.uniform(.04, .11) * streak
        rough -= .075 * streak
        oxide *= 1 - .95 * streak

        # Fine lengthwise abrasion at several scales, with a changing density
        # and stroke length. Its strongest effect is in local roughness.
        grain = (.49 * noise(15, 76) + .30 * noise(38, 144)
                 + .21 * noise(100, 205))
        coverage = .22 + .78 * smooth(.46 + .50 * noise(14, 9))
        abrasion = grain * coverage * rng.uniform(.65, 1.15)
        value += .025 * abrasion
        rough += .065 * abrasion

        # Incomplete transverse rubs, confined to a narrow part of one face.
        # Curvature, tilt, pressure and broken ends vary independently.
        handling = np.zeros_like(value)
        if rng.random() < .74:
            breakup = smooth(.60 + .55 * noise(28, 18))
            for j in range(rng.integers(1, 4)):
                cx, cy = rng.uniform(.13, .91), rng.uniform(.17, .83)
                dv = v - cy
                du = u - cx + rng.uniform(-.12, .12) * dv
                du = du + rng.uniform(-.30, .30) * dv ** 2
                stroke = np.exp(-(du / rng.uniform(.013, .045)) ** 2
                                - (dv / rng.uniform(.09, .28)) ** 2)
                stroke *= breakup * edge_fade * rng.uniform(.45, 1.)
                handling = np.maximum(handling, stroke)
        value += .048 * handling
        rough -= .18 * handling
        oxide *= 1 - .8 * handling

        # Restrained short-scale texture survives close inspection without
        # imposing a broadcast speckle or luminance highlight on the surface.
        fine = rng.standard_normal((rows, width), dtype=np.float32)
        value += .004 * fine + .007 * texture
        rough += .008 * fine

        data = np.stack((np.clip(value, .21, .82),
                         np.clip(rough, .17, .84),
                         np.clip(oxide, 0, 1)), axis=-1)
        atlas[top:bottom] = np.rint(data * 255).astype(np.uint8)

    return Image.fromarray(atlas)


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    generate().save(args.destination, format="PNG")
