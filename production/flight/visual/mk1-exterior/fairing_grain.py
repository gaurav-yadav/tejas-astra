"""V29. Original grain for the two reflective fairings at the base of the fin.
The port side occupies the upper half. Texel variations and strokes are
estimated from 0100, 0296 and f20180. Provide the existing art directory."""

from pathlib import Path
import sys

import numpy as np
from PIL import Image


WIDTH, HEIGHT = 1024, 384
NEUTRAL = np.array([168, 128, 128])


def field(seed):
    rng = np.random.default_rng(seed)
    x = -3.920 + (np.arange(WIDTH) + 0.5) * 0.500 / WIDTH
    z = 2.750 - (np.arange(HEIGHT)[:, None] + 0.5) * 0.190 / HEIGHT

    def noise(span_x, span_y):
        # Interpolate independent random knots, keeping long strokes along X.
        shape = (max(2, round(HEIGHT / span_y)), max(2, round(WIDTH / span_x)))
        knots = rng.standard_normal(shape).astype(np.float32)
        resized = Image.fromarray(knots).resize((WIDTH, HEIGHT), Image.Resampling.BICUBIC)
        values = np.asarray(resized)
        return (values - values.mean()) / values.std()

    # Approximate projected edges from scoops._side. The rolled end overlaps
    # the backing in XZ, so keep its polish narrow and intermittent.
    dz = z - 2.657
    station = (x + 3.889) / 0.944 - 0.19 * dz / 0.916
    half_height = 0.916 * np.interp(station, [0.045, 0.424], [0.084, 0.080])
    flange = np.minimum(half_height - abs(dz),
                        0.944 * np.minimum(station - 0.042, 0.456 - station))
    roll = np.hypot(x + 3.890, np.maximum(abs(dz) - 0.050, 0))
    edge = np.exp(-np.square(flange / 0.0032)) + np.exp(-np.square(roll / 0.0025))
    polish = edge * np.clip(0.44 + 0.32 * noise(21, 16) + 0.15 * noise(5, 4), 0, 1)

    cloud = 0.8 * noise(88, 51) + 0.5 * noise(31, 22)
    draw = 0.7 * noise(104, 6) + 0.6 * noise(39, 1.8)
    grain = noise(13, 1.2) * np.clip(0.9 + 0.25 * noise(70, 29), 0.3, 1.5)
    tint = 10 * cloud + 3 * draw + 2 * grain + 12 * polish
    roughness = 11 * noise(54, 33) - 10 * cloud + 13 * draw + 8 * grain - 32 * polish
    relief = 16 * grain + 6 * draw + 3 * noise(2, 2)

    # A broken dark ring around the existing V6 heads, more evident on
    # 5019 from behind. Vary the central glint across the two rows.
    for row in (-1, 1):
        for i in range(8):
            dz = row * (.067 + .0006*i)
            u = -3.889 + (-3.458 - .052*i + .19*dz + 3.889)*.944
            v = 2.657 + dz*.916
            dist = np.hypot((x-u)/.944, (z-v)/.916)
            contact = np.exp(-((dist-.00417)/.00146)**2)
            head = np.exp(-(dist/.00335)**2)
            tint -= rng.uniform(50, 101)*contact + rng.uniform(-4, 89)*head
            roughness += 20*contact + rng.uniform(-25, 13)*head
            relief -= 17*contact

    # Keep each half neutral through mip reduction, including the shared seam.
    layers = np.stack((tint, roughness, relief), axis=-1)
    layers -= layers.mean(axis=(0, 1))
    padding = np.minimum(np.arange(HEIGHT), np.arange(HEIGHT)[::-1])
    layers *= np.clip((padding[:, None, None] - 8) / 18, 0, 1)
    return np.rint(NEUTRAL + layers).clip(0, 255).astype(np.uint8)


if __name__ == "__main__":
    port = field(2801)
    starboard = field(2802)
    Image.fromarray(np.vstack((port, starboard))).save(Path(sys.argv[1]) / "V29-grain.png")
