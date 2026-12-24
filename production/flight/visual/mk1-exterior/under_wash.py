"""V17 shared fixed underside paint field. Run offline from the project root.

GoodReturns LA-5020 suggests broken warm grey in the exposed bays. AP Dubai
2025-11-21 and LA-5021 f20533 (14:16.40) support quieter open areas. Light,
occlusion and grading limit colour evidence. All placement and response are
original art choices in V16 game coordinates. Both wings share this field.

Read as linear data. Multiply brightness by 1 + .98*(R/168 - 1), add
.68*(G-128)/255 to roughness and use .24*(B-128)/255 for signed warmth.
The caller selects lower faces and masks the separate leading strip.
"""
from pathlib import Path

FILE = 'V17-lower-wash.png'
SIZE = (1856, 928)


def paint():
    import numpy as np
    from PIL import Image

    rng = np.random.default_rng(170521)
    width, height = SIZE
    step = 6.96 / width
    x = -4.16 + (np.arange(width, dtype='f')[None, :] + .5) * step
    y = 4.155 - (np.arange(height, dtype='f')[:, None] + .5) * step

    def noise(cols, rows):
        grid = rng.standard_normal((rows, cols), dtype='f')
        return np.asarray(Image.fromarray(grid).resize(SIZE, Image.Resampling.BICUBIC))

    def fade(value):
        t = np.clip(value, 0., 1.)
        return t * t * (3. - 2. * t)

    # Approximate V16 nose of each wing section. Roll off well inside
    # the perimeter so the separate strip can finish the transition.
    front = np.interp(y, [.79, .946, 1.102, 1.18, 1.272, 1.456, 1.64,
                          1.852, 2.276, 2.70, 3.212, 3.468, 3.724, 3.98, 4.10],
                      [2.422, 2.253, 2.041, 1.907, 1.716, 1.243, .778,
                       .336, -.492, -1.28, -2.218, -2.661, -3.039, -3.487, -3.869])
    inset = front.astype('f') - x
    mask = fade((inset - .27) / .23) * fade((x + 4.104) / .18)
    mask *= fade((4.113 - y) / .115) * fade((y - .79) / .34)

    # Soft differences in paint batches, shorter cloudy disturbances and
    # elongated wiping texture. Keep the smallest variations connected.
    base = .74 * noise(11, 7) + .36 * noise(24, 15)
    cloud = .61 * noise(38, 23) + .38 * noise(79, 48) + .19 * noise(182, 97)
    drag = .54 * noise(16, 84) + .31 * noise(42, 185) + .16 * noise(95, 284)
    haze = .62 * noise(23, 12) + .34 * noise(69, 29)
    tooth = .48 * noise(128, 75) + .26 * noise(281, 137)

    stain = np.zeros_like(base)
    buff = np.zeros_like(base)
    # Feathered patches and shorter wipes. Positive weights leave residue,
    # negative weights lift it. Offsets are independent of any printed art.
    for cx, cy, run, spread, slope, weight in (
        (.76, 1.38, .43, .14, -.12, .52),
        (-.34, 1.53, .79, .19, .04, .68),
        (-.62, 1.44, .42, .054, .06, -.55),
        (-1.63, 1.24, .61, .087, -.03, .66),
        (-2.69, 1.61, .67, .24, -.10, -.48),
        (-3.49, 1.88, .42, .115, .05, .85),
        (-1.09, 2.06, .36, .092, .18, .63),
        (-1.94, 2.31, .64, .172, -.08, .82),
        (-2.21, 2.39, .42, .061, -.06, -.75),
        (-3.24, 2.56, .58, .26, .22, .67),
        (-2.73, 2.91, .32, .105, -.17, .89),
        (-3.64, 3.13, .35, .093, -.03, .76),
        (-3.33, 3.46, .36, .148, .13, -.56),
        (-3.85, 3.84, .26, .088, -.09, .58),
    ):
        # Evaluate only the overlapping portion of each wash.
        left = max(0, int((cx - 3 * run + 4.16) / step))
        right = min(width, int((cx + 3 * run + 4.16) / step) + 1)
        top = max(0, int((4.155 - cy - 3 * spread - abs(slope)) / step))
        bottom = min(height, int((4.155 - cy + 3 * spread + abs(slope)) / step) + 1)
        region = np.s_[top:bottom, left:right]
        u = (x[:, left:right] - cx) / run
        v = (y[top:bottom] - cy - slope * u) / spread
        u = u + .21 * cloud[region]
        v = v + .27 * haze[region] + .17 * drag[region]
        patch = np.exp(-u*u - v*v)
        if weight > 0:
            stain[region] += weight * patch
        else:
            buff[region] -= weight * patch

    stain *= fade(.74 + .39 * cloud + .41 * drag + .29 * tooth)
    buff *= fade(.66 - .37 * cloud + .51 * drag)
    # Let the rubbed paint break up in the reflection before the diffuse.
    rub = drag * fade(.32 + .44 * haze + .54 * stain + .62 * buff)
    tone = 5.5 * base + 5.3 * cloud + 2.7 * tooth + 6.2 * rub - 24 * stain + 17 * buff
    rough = 7 * base + 13 * haze + 10 * tooth - 16 * rub + 26 * stain - 25 * buff
    warmth = 9 * haze - 6 * cloud + 7 * rub + 51 * stain - 17 * buff
    pixels = np.empty((height, width, 3), dtype=np.uint8)
    for channel, (neutral, delta, limit) in enumerate(((168, tone, 29),
                                                       (128, rough, 42),
                                                       (128, warmth, 62))):
        assert np.isfinite(delta).all()
        pixels[:, :, channel] = neutral + np.rint(mask * np.clip(delta, -limit, limit))
    return Image.fromarray(pixels)


if __name__ == '__main__':
    target = Path('.research/mk1-exterior/art') / FILE
    target.parent.mkdir(parents=True, exist_ok=True)
    paint().save(target, compress_level=6)
