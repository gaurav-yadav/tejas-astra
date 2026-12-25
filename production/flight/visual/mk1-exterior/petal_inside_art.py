"""V34 inner lining data map. Run from the project root with an optional art directory."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image


WIDTH = 1536
STRIP = 384
COUNT = 12
ART = Path(".research/mk1-exterior/art")


def bell(distance, spread):
    return np.exp(-0.5 * (distance / spread) ** 2)


def panel(index):
    rng = np.random.default_rng(3400 + index)
    u = (np.arange(WIDTH, dtype=np.float32)[None, :] + .5) / WIDTH
    v = (np.arange(STRIP, dtype=np.float32)[:, None] + .5) / STRIP

    def noise(cols, rows):
        samples = rng.standard_normal((rows, cols), dtype=np.float32)
        field = Image.fromarray(samples).resize((WIDTH, STRIP), Image.Resampling.BICUBIC)
        return np.asarray(field)

    # V33 petals.point places strip 0 on the inner wall visible in f06769 and f06780.
    # The falloff in wear on the hidden half is an art assumption.
    strength = .76 + .24 * np.cos(index * 2 * np.pi / COUNT)
    cloud = noise(7, 5)
    streak = noise(12, 71)
    fleck = noise(145, 99)
    grain = noise(WIDTH, STRIP)
    edge = np.minimum(v, 1 - v)
    # Return to a common value at each strip boundary for filtered sampling.
    fade = np.clip((edge - .006) / .032, 0, 1)
    shoulder = bell(edge - .104 + .009 * cloud, .068)
    soot = shoulder * np.clip(.55 + .26 * noise(22, 12) + .18 * streak
                              + .16 * noise(77, 41) + .13 * fleck, 0, 1.4)

    wear = 3.6 * cloud + 1.7 * streak + .9 * fleck
    wear += rng.uniform(-4, 4) - 26 * soot
    for side in (.29, .71):
        centre = side + rng.uniform(-.055, .055) + .018 * cloud
        wear -= bell(v - centre, .071) * (5 + 2 * noise(9, 3))

    # Short, broken washes running inward from different points on the lip.
    for _ in range(rng.integers(2, 6)):
        track = rng.uniform(.18, .82) + rng.uniform(-.06, .06) * u
        wash = bell(v - track, rng.uniform(.009, .029))
        wash *= bell(u - rng.uniform(.04, .65), rng.uniform(.035, .13))
        wear -= wash * (rng.uniform(3, 10) + streak)

    # Narrow distressed shelves flanking the seam in the 04:42 close-ups.
    # Use the same broad field to break the scuff line and the dull patches.
    crest=bell(edge-.099+.005*cloud,.047)
    broken=noise(32,11)+.7*noise(61,15)+.38*cloud+.34*fleck
    patches=crest*np.clip((broken-.57)/1.48,0.,1.)
    dust=bell(edge-.207+.0013*streak,.0069)
    rub=bell(edge-.224+.003*cloud,.012)
    wear+=crest*(24.+7.*streak)+rub*9.-dust*44.
    wear-=patches*np.clip(81.+29.*cloud,38.,107.)
    wear-=bell(edge-.029,.028)*24.

    # Two pairs. Keep a soft stain outside the small dark cores.
    dots = np.zeros_like(cloud)
    for x in (.307, .439, .652, .711):
        x+=rng.uniform(-.004,.004)
        y = .504 + rng.uniform(-.012, .012)
        radius = np.hypot((u - x) / .0098, (v - y) / .028)
        dots += np.clip((1.13 - radius) / .32, 0, 1)
        wear -= 14 * bell(radius, 1.34)

    tone = 182 - 33 * u ** 1.8 + fade * (strength * wear + 1.2 * grain)
    tone *= 1 - .84 * dots
    roughness = 128 + fade * strength * (5 * cloud + 4 * streak + 22 * soot
                                         + 3 * fleck + 2 * grain) + 20 * dots + fade*(patches*34.-crest*29.)
    height = 128 + fade * (1.1 * grain + .8 * fleck + soot * (2 * fleck - 3)) - 24 * dots - fade*(dust*29.+patches*11.)
    packed = np.stack((tone, roughness, height), axis=-1)
    return np.clip(np.rint(packed), 0, 255).astype(np.uint8)


def main(directory):
    atlas = np.empty((STRIP * COUNT, WIDTH, 3), dtype=np.uint8)
    for index in range(COUNT):
        start = index * STRIP
        atlas[start:start + STRIP] = panel(index)
    # Pillow starts at the top, Blender V starts at the bottom.
    directory.mkdir(parents=True, exist_ok=True)
    Image.fromarray(atlas[::-1]).save(directory / "V34-inner.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ART)
