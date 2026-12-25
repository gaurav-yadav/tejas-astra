"""V58 optional tank coat. Run offline with the existing art directory.

Local observations only. The spot count, shaded portions of the wrap and
matching wall finishes on the opposite side are inherited V9 art estimates.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from tank_paint import BOUNDS, SIZE, START, TONE, WALL, WRAP, atwall


def region(coat, left, right, top, bottom):
    """Writable coat view and pixel centres in tank_paint sheet coordinates."""
    x0, y0, width, height = BOUNDS
    sx, sy = SIZE[0] / width, SIZE[1] / height
    i, j = int((left - x0) * sx), int((right - x0) * sx) + 1
    k, m = int((top - y0) * sy), int((bottom - y0) * sy) + 1
    x = x0 + (np.arange(i, j)[None, :] + .5) / sx
    y = y0 + (np.arange(k, m)[:, None] + .5) / sy
    return coat[k:m, i:j], x, y


def falloff(distance):
    """Compact soft brush with zero slope at the edge."""
    t = np.clip(1 - np.abs(distance), 0, 1)
    return t * t * (3 - 2 * t)


def bands(coat, rng):
    # 0841 and f20533 show dark points along the forward join.
    # 0100 is much quieter. Keep the V9 footprint and vary the fill within
    # each head so the row survives filtering without a heavier outline.
    for index in range(30):
        centre = START + WRAP * (index + .21) / 30
        patch, x, y = region(coat, .448, .470, centre - .010, centre + .010)
        radius = np.hypot(x - .459, y - centre)
        core = falloff((radius - .00385).clip(min=0) / .0043)
        value, rough, height = patch.transpose(2, 0, 1)
        value -= core * np.maximum(value - rng.uniform(36, 66), 0)
        rough += core * (156 - rough)
        height -= core * np.maximum(height - 85, 0)

    # Scatter small changes of gloss within the strong reflection. Use
    # periodic distances at the crown. No fixed light stripe in reflectance.
    for seam, strength in ((.469, 1.), (-1.78, .45)):
        patch, x, y = region(coat, seam - .105, seam + .060, START, START + WRAP)
        rough = patch[:, :, 1]
        delta = np.zeros_like(rough)
        for _ in range(145):
            dx = x - seam - rng.uniform(-.072, .038)
            dy = (y - START - rng.uniform(0, WRAP) + WRAP / 2) % WRAP - WRAP / 2
            brush = falloff(np.hypot(dx / rng.uniform(.011, .036),
                                     dy / rng.uniform(.004, .018)))
            delta += brush * rng.uniform(-24, 26)
        mask = (y >= START) & (y < START + WRAP)
        rough += mask * strength * np.clip(delta, -27, 27)

    # Put the fine, broken specular response on the paint itself.
    # In 0841 the bright spots continue well away from the join. Keep
    # these marks out of the colour channel and tile around the shell.
    patch, x, y = region(coat, -.92, 1.829, START, START + WRAP)
    value, rough, height = patch.transpose(2, 0, 1)
    def scuff(width, rows):
        seeds = rng.standard_normal((rows, width), dtype=np.float32)
        tile = np.concatenate((seeds[-1:], seeds, seeds[:1]))
        total = patch.shape[0]
        pad = int(np.ceil(total / rows))
        up = Image.fromarray(tile).resize((len(x[0]), total + 2 * pad), Image.Resampling.BICUBIC)
        return np.asarray(up)[pad:pad+total]
    weight = np.clip((x + .92) / .74, 0., 1.) * np.clip((1.829 - x) / .45, 0., 1.)
    weight = weight * ((y >= START) & (y <= START + WRAP))
    cloud = scuff(18, 20) * .71 + scuff(39, 47) * .58
    bits = scuff(198, 213) * .7 + scuff(260, 287) * .53
    mottle = weight * np.clip(.6 + .25 * cloud, .18, 1.)
    rough += np.clip(23.5 * bits - 5.4 * cloud, -42., 42.) * mottle
    height += 5.9 * bits * mottle


def wall(coat):
    # Singapore 5017 and 0100. Restrict the sheen to the existing short
    # strip below the double dots. Leave the central interruption and the
    # six original points registered to the base map.
    for side in (-1, 1):
        origin = atwall(-.901, side)
        patch, x, y = region(coat, origin - .311, origin + .311, WALL - .080, WALL - .016)
        along = x - origin
        h = WALL - y
        taper = falloff((np.abs(along) - .175).clip(min=0) / .132)
        strip = taper * falloff((h - .047) / .024)
        gap = falloff((np.abs(along) - .014).clip(min=0) / .016)
        value, rough, _ = patch.transpose(2, 0, 1)
        rough -= strip * (1 - gap) * 22
        value += strip * (1 - gap) * 8
        value -= gap * falloff((h - .047) / .013) * 28
        for station in (-1.241, -1.137, -1.02, -.756, -.691, -.588):
            spot = falloff(np.hypot(x - atwall(station, side), h - .044) / .007)
            value -= spot * np.maximum(value - 64, 0)

        # Small aft return visible in the low quarter. Follow the existing
        # patch and its single point, with no new perimeter stroke.
        rear = atwall(-1.886, side)
        patch, x, y = region(coat, rear - .060, rear + .060, WALL - .112, WALL - .066)
        face = falloff((x - rear) / .060) * falloff((WALL - y - .089) / .022)
        patch[:, :, 1] -= 15 * face


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("art", type=Path)
    directory = parser.parse_args().art
    with Image.open(directory / TONE) as source:
        if source.size != SIZE or source.mode != "RGB":
            raise ValueError(f"Expected {TONE} to be RGB at {SIZE}")
        coat = np.array(source, dtype=np.float32)
    bands(coat, np.random.default_rng(5809))
    wall(coat)
    pixels = np.clip(np.rint(coat), 0, 255).astype(np.uint8)
    Image.fromarray(pixels).save(directory / "V58-bands.png", compress_level=7)


if __name__ == "__main__":
    main()
