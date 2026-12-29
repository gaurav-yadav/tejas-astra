"""Asset-free C09 checks. Only the artist modules need NumPy and Pillow."""
from collections import Counter
from itertools import combinations
from math import hypot, isfinite
import unittest

import geometry
import palette
import webbing
from forms import volume6


def shoulder_seeds():
    # Straight upper runs ending just before the first drape control in mm.
    seeds = {}
    for name, count, sign in zip(geometry.WEB, (61, 56), (1, -1), strict=True):
        x, y, z, _ = webbing.DRAPE[name[-1]][0]
        seeds[name] = [
            (x - 3 * step + 0.8 * h, y + sign * u, z + 4 * step + 0.6 * h)
            for step in range(37, 37 - count, -1)
            for u, h in webbing.EDGE
        ]
    return seeds


def edges(loop):
    return zip(loop, loop[1:] + loop[:1])


def twice_area(points):
    return sum(x * v - y * u for (x, y), (u, v) in edges(points))


class GeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kit = geometry.shapes(shoulder_seeds())

    def test_kit(self):
        self.assertEqual(len(self.kit.parts), 22)
        self.assertCountEqual(self.kit.parts, geometry.NAMES)

    def test_closed_outward_solids(self):
        for name, shape in self.kit.parts.items():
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

    def test_face_areas_and_uvs(self):
        for name, shape in self.kit.parts.items():
            for i, (face, uv, patch) in enumerate(zip(
                    shape.faces, shape.uvs, shape.patches, strict=True)):
                with self.subTest(part=name, face=i, patch=patch):
                    self.assertEqual(len(set(face)), len(face))
                    # Newell area vector via cyclic projections, including concave caps.
                    x, y, z = zip(*(shape.vertices[j] for j in face))
                    area = hypot(*(twice_area(list(zip(a, b))) for a, b in
                                   ((x, y), (y, z), (z, x))))
                    self.assertTrue(isfinite(area) and area > 0)
                    self.assertEqual(len(uv), len(face))
                    self.assertTrue(all(isfinite(t) and 0 <= t <= 1 for pair in uv for t in pair))
                    self.assertGreater(abs(twice_area(uv)), 0)

    def test_palette(self):
        layout = palette.pack()
        self.assertEqual(layout, palette.pack())
        sizes = palette.rectangles()
        keys = [(kind, key) for kind, key, *_ in layout]
        self.assertCountEqual(keys, sizes.keys())
        self.assertSetEqual(self.kit.tiles(), set(keys))
        boxes = []
        pad = palette.PAD
        self.assertGreater(pad, 0)
        for kind, key, x, y, w, h in layout:
            self.assertEqual((w, h), sizes[kind, key])
            box = x - pad, y - pad, x + w + pad, y + h + pad
            self.assertTrue(all(0 <= t <= palette.SIZE for t in box), (kind, key))
            boxes.append(box)
        for a, b in combinations(boxes, 2):
            self.assertTrue(a[2] <= b[0] or b[2] <= a[0] or
                            a[3] <= b[1] or b[3] <= a[1], (a, b))
