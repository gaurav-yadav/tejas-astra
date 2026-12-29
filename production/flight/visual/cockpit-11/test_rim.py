"""Offline C11 checks using rounded V82 stations in model millimetres."""
from collections import Counter
from itertools import combinations
from math import hypot
import unittest

import numpy as np

import rim_parts
import rim_maps
import enamel
from forms import volume6


def liners():
    # Inner feet, aft to forward. Only the right liner has the short jog.
    stations = [
        (3474, 385, 2347), (3390, 392, 2353), (3307, 397, 2359), (3225, 402, 2366),
        (3145, 405, 2372), (3079, 407, 2377), (3014, 408, 2382), (2949, 409, 2386),
        (2885, 408, 2391), (2820, 406, 2397), (2746, 402, 2405), (2672, 397, 2414),
        (2598, 391, 2422), (2524, 386, 2430), (2450, 381, 2436), (2394, 378, 2439),
        (2338, 376, 2440), (2282, 375, 2440), (2238, 373, 2441),
    ]
    right = stations[:4] + [(3213, 402, 2367), (3208, 402, 2369), (3184, 403, 2369)] + stations[4:]
    section = [(0, 0), (0, 21), (1, 22.5), (3, 23), (6, 23), (8, 21.5), (8, 0)]
    return {
        'SM_TJ_In_SillLiner_' + side: [
            (x, sign * (y + dy), z + dz) for x, y, z in rows for dy, dz in section
        ]
        for side, sign, rows in [('L', 1, stations), ('R', -1, right)]
    }


def edges(loop):
    return zip(loop, loop[1:] + loop[:1])


def twice_area(points):
    return sum(x * v - y * u for (x, y), (u, v) in edges(points))


class RimTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trim = rim_parts.Trim(liners())

    def test_required_liners(self):
        baseline = liners()
        self.assertCountEqual(self.trim.parts, baseline)
        for name, points in baseline.items():
            for replacement in (None, points[:-1], points + points[:1]):
                trial = baseline.copy()
                if replacement is None:
                    del trial[name]
                else:
                    trial[name] = replacement
                with self.subTest(side=name, size=replacement and len(replacement)):
                    with self.assertRaises(ValueError):
                        rim_parts.Trim(trial)

    def test_closed_outward_shells(self):
        for name, shape in self.trim.parts.items():
            self.assertTrue(shape.solids, name)
            start = first = 0
            for offset, size, index, count in shape.solids:
                with self.subTest(part=name, solid=offset):
                    self.assertEqual((offset, index), (start, first))
                    faces = shape.faces[index:index + count]
                    directed = Counter(edge for face in faces for edge in edges(face))
                    self.assertEqual({a for a, b in directed}, set(range(offset, offset + size)))
                    for (a, b), uses in directed.items():
                        self.assertEqual((uses, directed[b, a]), (1, 1), (a, b))
                    self.assertGreater(volume6(shape.vertices, faces), 0)
                start += size
                first += count
            self.assertEqual((start, first), (len(shape.vertices), len(shape.faces)))

    def test_faces_and_swatch_uvs(self):
        for name, shape in self.trim.parts.items():
            for i, (face, uv, patch) in enumerate(zip(
                    shape.faces, shape.uvs, shape.patches, strict=True)):
                with self.subTest(part=name, face=i, patch=patch):
                    self.assertEqual(len(set(face)), len(face))
                    x, y, z = zip(*(shape.vertices[j] for j in face))
                    area = hypot(*(twice_area(list(zip(a, b))) for a, b in
                                   ((x, y), (y, z), (z, x))))
                    self.assertTrue(0 < area < float('inf'))
                    self.assertEqual(len(uv), len(face))
                    self.assertTrue(all(0 <= t <= 1 for pair in uv for t in pair))
                    self.assertGreater(abs(twice_area(uv)), 0)

    def test_padded_layout(self):
        tiles = list(rim_maps.layout())
        self.assertEqual(tiles, list(rim_maps.layout()))
        self.assertCountEqual([(kind, tag) for kind, tag, *_ in tiles], self.trim.tiles())
        pad = rim_maps.PAD
        self.assertGreater(pad, 0)
        boxes = []
        for kind, tag, x, y, w, h in tiles:
            self.assertGreater(min(w, h), 0)
            box = x - pad, y - pad, x + w + pad, y + h + pad
            self.assertTrue(all(0 <= t <= rim_maps.SIZE for t in box), (kind, tag))
            boxes.append(box)
        for a, b in combinations(boxes, 2):
            self.assertTrue(a[2] <= b[0] or b[2] <= a[0] or
                            a[3] <= b[1] or b[3] <= a[1], (a, b))

    def test_enamel_fields(self):
        for kind, tag, x, y, w, h in rim_maps.layout():
            with self.subTest(kind=kind, tag=tag):
                fields = enamel.sample(kind, tag, w, h)
                self.assertEqual(len(fields), len(rim_maps.FILES))
                repeat = enamel.sample(kind, tag, w, h)
                for field, other in zip(fields, repeat, strict=True):
                    self.assertEqual(field.shape, (h, w, 3))
                    self.assertEqual(field.dtype, np.uint8)
                    np.testing.assert_array_equal(field, other)
