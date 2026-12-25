"""V38 fixed centre paint. Run offline with project Python -B.

V1_CentreSkin, V12Web. R scales value about 168, G offsets roughness
about 128 (.76 / 255 per step), B is shallow relief about 128.
All locations are authored V12 sheet coordinates. No photo inputs.

Local roll views, References/Mk1-fZs1dI_lHNo/detail:
f20533 14:16.40  High confidence in the divided dark group, four strokes,
                 short pale pair opposite the division and uneven end row.
f20531 14:16.31  Same pass. Small lights around the stepped boundary change
                 strength. Medium confidence in which areas catch light.
f17478 12:08.98  Oblique supporting view. The divider and one pale dash
                 carry at distance. Identity and fine edge shapes uncertain.
The finish islands, broken rims, flecks and height differences are original
paint choices. Glare and shadow positions vary with the camera and light.
"""
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

import keel_detail


ART = Path(__file__).resolve().parents[4] / ".research" / "mk1-exterior" / "art"
FILE = "V38-field.png"
SIZE = (2640, 1128)


class MemoryPNG(BytesIO):
    """Give Sheet.save its path metadata while retaining the V12 PNG in RAM."""

    name = keel_detail.FILE
    parent = ART

    def stat(self):
        return SimpleNamespace(st_size=self.getbuffer().nbytes)


def original():
    sheet = keel_detail.artwork()
    assert (sheet.x, sheet.y, sheet.dx, sheet.dy) == keel_detail.BOUNDS
    assert sheet.size == SIZE
    with MemoryPNG() as stream:
        sheet.save(stream)
        with Image.open(stream) as image:
            assert image.mode == "RGB" and image.size == SIZE
            return np.array(image, copy=True)


def ramp(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


class Field:
    """Accumulate signed RGB offsets locally, quantize only once."""

    def __init__(self):
        x0, y0, width, height = keel_detail.BOUNDS
        # Inside the narrowest run of shelf30a slot 0. Both V05 pairs
        # project into the spare bands near +/- .401 after the V12 fold.
        self.region = np.s_[276:852, 132:2076]
        rows, cols = self.region
        self.x = x0 + (np.arange(cols.start, cols.stop) + .5) * width / SIZE[0]
        self.y = y0 + (np.arange(rows.start, rows.stop) + .5) * height / SIZE[1]
        shape = (len(self.y), len(self.x))
        self.delta = np.zeros((*shape, 3), dtype=np.float32)
        rng = np.random.default_rng(3821)

        def variation(nx, ny):
            values = rng.standard_normal((ny, nx), dtype=np.float32)
            return np.asarray(Image.fromarray(values).resize(shape[::-1], Image.Resampling.BICUBIC))

        # Modulate stroke coverage with connected patches of different sizes.
        # No scatter over untouched paint or independent bump grain.
        self.flow = variation(34, 17)
        self.tooth = variation(132, 68)

    def touch(self, x, y, rx, ry, rgb, *, slope=0., power=2, breakup=.16):
        """Soft brush with half axes rx, ry. Higher powers square the shoulders."""
        col = slice(*self.x.searchsorted([x - rx, x + rx]))
        reach = ry + abs(slope) * rx
        row = slice(*self.y.searchsorted([y - reach, y + reach]))
        dx = self.x[col] - x
        dy = self.y[row, None] - y - slope * dx
        radius = (dx / rx) ** power + (dy / ry) ** power
        mask = ramp(1 - radius)
        weight = 1 + breakup * (self.flow[row, col] + .65 * self.tooth[row, col])
        self.delta[row, col] += (mask * np.clip(weight, 0, 1.5))[..., None] * np.asarray(rgb)

    def edge(self, a, b, width, rgb, breakup=.24):
        """Short worn stroke with soft ends and a narrow cross section."""
        x, y = a
        u, v = b
        col = slice(*self.x.searchsorted([min(x, u) - width, max(x, u) + width]))
        row = slice(*self.y.searchsorted([min(y, v) - width, max(y, v) + width]))
        dx = self.x[col] - x
        dy = self.y[row, None] - y
        length2 = (u - x) ** 2 + (v - y) ** 2
        t = np.clip((dx * (u - x) + dy * (v - y)) / length2, 0, 1)
        distance = np.hypot(dx - t * (u - x), dy - t * (v - y))
        mask = ramp(1 - distance / width)
        weight = 1 + breakup * (.55 * self.flow[row, col] + self.tooth[row, col])
        self.delta[row, col] += (mask * np.clip(weight, 0, 1.4))[..., None] * np.asarray(rgb)

    def finish(self, base):
        # Fade inside the mask. Copy all remaining V12 pixels byte for byte.
        margin = np.minimum(self.x + 2.390, -.770 - self.x)
        fade = ramp(margin / .022) * ramp((.240 - abs(self.y[:, None])) / .013)
        result = base.copy()
        rgb = base[self.region].astype(np.float32)
        rgb += np.clip(self.delta, (-64, -76, -42), (96, 60, 39)) * fade[..., None]
        result[self.region] = np.clip(np.rint(rgb), 0, 255).astype(np.uint8)
        assert np.array_equal(result[:276], base[:276])
        assert np.array_equal(result[852:], base[852:])
        return Image.fromarray(result)


def surround(field):
    brush, edge = field.touch, field.edge
    # Unequal satin fields on the existing aft panels. Keep the dark oblong
    # dominant, with a narrower polished return on its long edge.
    brush(-2.185, .082, .202, .172, (-16, 23, 0), slope=-.12)
    brush(-2.225, -.15, .182, .104, (13, -27, 0), power=4)
    brush(-2.212, -.038, .063, .061, (-13, 27, -3), power=6)
    brush(-2.217, .068, .057, .050, (21, -33, 4), power=6)
    brush(-2.037, -.213, .061, .055, (10, -18, 3), power=6)
    brush(-2.013, .106, .105, .189, (-17, 19, -3), power=4)
    brush(-1.839, .128, .148, .086, (16, -30, 1), slope=.14)
    brush(-1.779, -.090, .159, .095, (-12, 18, 0), slope=-.22)
    for x, start, end, width in [
        (-2.076, -.033, .041, .005), (-2.076, .078, .128, .003),
        (-1.950, .085, .120, .006), (-1.950, .166, .233, .0035),
        (-2.346, -.197, -.067, .004), (-2.344, .048, .209, .005),
    ]:
        edge((x, start), (x, end), width, (36, -32, 15))
    edge((-2.066, -.051), (-1.990, -.051), .005, (-31, 22, -17))
    edge((-2.084, .095), (-2.079, .119), .003, (43, -38, 12))
    edge((-1.941, .100), (-1.932, .108), .004, (44, -29, 9))
    # The two pale strokes in the roll are unequal. The first almost
    # disappears in the oblique view. Keep their paint slightly smoother.
    for x, y, span, gain in [(-2.035, -.161, .046, 58), (-2.056, -.207, .034, 42)]:
        brush(x, y, span, .013, (18, -15, 0))
        edge((x - span / 2, y), (x + span / 2, y + .001), .006, (gain, -32, 12), .12)
    edge((-2.243, -.151), (-2.217, -.151), .004, (36, -24, 8))
    edge((-2.197, -.030), (-2.179, -.030), .003, (29, -21, 6))
    edge((-2.143, -.211), (-2.144, -.174), .003, (-23, 15, -11))
    edge((-2.123, .056), (-2.120, .144), .006, (-14, 14, -5))


def row(field):
    brush, edge = field.touch, field.edge
    # Four dark strokes read as a group even after mip reduction. Alternate
    # broad paint response between gaps, break the narrow rims independently.
    brush(-1.313, -.012, .306, .215, (12, -18, 0), power=6)
    brush(-1.383, .090, .193, .089, (-22, 35, 0), slope=-.13)
    brush(-1.277, -.109, .155, .080, (11, -19, 0), slope=.09)
    brush(-1.533, -.101, .084, .120, (-15, 25, -2), power=4)
    brush(-1.096, .056, .132, .151, (-10, 18, 0), slope=.22)
    for x, lo, hi, gain in [
        (-1.439, -.122, .042, 38), (-1.3576, -.064, .129, 50),
        (-1.2762, .013, .092, 34), (-1.1954, -.121, -.021, 45),
    ]:
        brush(x, .001, .032, .152, (-24, 16, -6), power=6)
        edge((x - .014, lo), (x - .014, hi), .0045, (gain, -41, 19), .39)
        edge((x + .013, lo * .8), (x + .013, hi), .004, (-27, 15, -16))
    edge((-1.374, .072), (-1.372, .102), .003, (45, -27, 11))
    edge((-1.270, .134), (-1.286, .134), .003, (48, -36, 12))
    edge((-1.187, -.126), (-1.181, -.106), .0035, (38, -26, 8))
    edge((-1.566, -.210), (-1.333, -.210), .005, (17, -25, 7))
    edge((-1.301, .215), (-1.062, .215), .004, (-19, 14, -7))


def accents(field):
    brush, edge = field.touch, field.edge
    # Broken changes of finish at the V12 step and around the two small ends.
    brush(-1.713, -.151, .041, .038, (22, -32, 4), power=6)
    brush(-1.715, .155, .041, .038, (-24, 23, -3), power=6)
    brush(-1.647, .092, .063, .120, (-14, 25, 0), slope=.42)
    brush(-.908, -.011, .069, .212, (-12, 22, -2), power=8)
    brush(-.929, -.098, .046, .049, (24, -42, 4))
    brush(-.942, .085, .066, .044, (-19, 17, -2))
    for start, end in [
        ((-1.606, -.214), (-1.606, -.103)),
        ((-1.639, -.061), (-1.639, .011)),
        ((-1.637, .088), (-1.606, .121)),
        ((-1.606, .142), (-1.606, .227)),
        ((-.975, -.157), (-.975, -.058)),
        ((-.840, .087), (-.840, .189)),
    ]:
        edge(start, end, .0055, (-27, 17, -11))
        edge((start[0] + .005, start[1]), (end[0] + .005, end[1]),
             .0038, (33, -31, 13), .42)
    # Isolated clusters, with quiet paint between. Positive offsets catch
    # light at the existing V12 heads. Negative strokes stay short and soft.
    for x, y, dx, dy, radius in [
        (-1.755, .137, .018, -.003, .005), (-1.759, .155, .006, .002, .004),
        (-1.704, .121, .012, -.004, .006), (-1.686, .095, .009, .004, .004),
        (-1.668, .056, .021, .003, .004), (-1.681, .046, .006, .001, .003),
        (-1.667, -.098, .019, -.002, .005), (-1.744, -.150, .004, .011, .003),
        (-1.880, .114, .013, -.004, .004), (-2.110, .081, .008, .001, .004),
        (-.978, -.115, .009, .003, .005), (-.966, -.089, .017, .007, .006),
        (-.949, .022, .019, -.004, .005), (-.930, .043, .008, .002, .004),
        (-.897, .087, .009, .009, .004), (-.874, -.099, .004, -.016, .004),
    ]:
        edge((x, y), (x + dx, y + dy), radius, (72, -47, 17), .32)
    edge((-1.740, -.141), (-1.740, -.087), .006, (-53, 21, -21))
    edge((-1.734, -.104), (-1.734, -.084), .003, (41, -39, 12))
    edge((-1.765, .177), (-1.701, .196), .009, (-34, 25, -8))
    edge((-.961, -.124), (-.939, -.116), .005, (-39, 27, -12))
    edge((-.962, .064), (-.946, .085), .004, (-27, 19, -8))


if __name__ == "__main__":
    base = original()
    field = Field()
    surround(field)
    row(field)
    accents(field)
    field.finish(base).save(ART / FILE, compress_level=7)
