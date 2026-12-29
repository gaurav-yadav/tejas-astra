"""Run with .venv/bin/python -B production/flight/visual/cockpit-24/test_face.py."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'cockpit-19'))
import flanks
import forms
import geometry
import planes
import surrounds
import face_divisions


def local(x, y, z):
    return -227 - y, x - 3276, z - 2272 - .065 * (x - 3290)


def bounds(shape, solid):
    # Two oblique separating axes clear the flared shoulder past both screws.
    i, n, _, _ = solid
    points = (local(*p) for p in shape.vertices[i:i+n])
    axes = zip(*((u, v, h, u + .27*v, u - .27*v) for u, v, h in points))
    return [(min(q), max(q)) for q in axes]


def gap(a, b):
    return max(max(lo - d, c - hi) for (lo, hi), (c, d) in zip(a, b))


def area2(points):
    return sum(u*y - v*x for (u, v), (x, y) in zip(points, points[1:] + points[:1]))


class FaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kits = flanks.parts()
        cls.controls = cls.kits[0]
        cls.old = deepcopy(cls.controls)
        cls.panel = cls.controls.parts['SidePanel_R']
        cls.start = len(cls.panel.solids)
        face_divisions.apply(cls.controls)
        cls.added = cls.panel.solids[cls.start:]

    def test_append_only(self):
        self.assertEqual(self.controls.parts.keys(), self.old.parts.keys())
        self.assertEqual(self.controls.tiles(), self.old.tiles())
        self.assertEqual(len(self.added), 8)
        for name, prior in self.old.parts.items():
            shape = self.controls.parts[name]
            for field in ('vertices', 'faces', 'uvs', 'smooth', 'patches', 'solids'):
                old, new = getattr(prior, field), getattr(shape, field)
                self.assertEqual(old, new[:len(old)] if shape is self.panel else new)
        with self.assertRaises(ValueError):
            face_divisions.apply(deepcopy(self.controls))

    def test_shells(self):
        p = self.panel
        prior = self.old.parts[p.name]
        end = len(prior.vertices), len(prior.faces)
        for i, n, k, m in self.added:
            self.assertEqual((i, k), end)
            end = i+n, k+m
            faces = p.faces[k:k+m]
            edges = Counter((a, b) for f in faces for a, b in zip(f, f[1:] + f[:1]))
            self.assertEqual({a for a, _ in edges}, set(range(i, i+n)))
            self.assertTrue(all(a != b and c == edges[b, a] == 1 for (a, b), c in edges.items()))
            self.assertEqual(n - len(edges)//2 + m, 2)
            self.assertGreater(forms.volume6(p.vertices, faces), 0)
            for j, face in enumerate(faces, k):
                uv = p.uvs[j]
                self.assertIsNone(p.patches[j][1])
                self.assertEqual(len(face), len(uv))
                self.assertTrue(all(0 <= t <= 1 for pair in uv for t in pair))
                self.assertGreater(abs(area2(uv)), 1e-9)
                # A collapsed diagonal at a bend can still have valid UVs.
                xyz = [p.vertices[t] for t in face]
                areas = (area2([(q[d], q[(d+1)%3]) for q in xyz]) for d in range(3))
                self.assertGreater(max(map(abs, areas)), 1e-6, j)
        self.assertEqual(end, (len(p.vertices), len(p.faces)))
        self.assertTrue(all(len(a) == len(p.faces) for a in (p.uvs, p.smooth, p.patches)))
        self.assertFalse(planes.overlaps(p, min_mm2=0))

    def test_plate_contacts(self):
        shelf = geometry.Kit({})
        surrounds.build(shelf)
        boxes = {(s.name, j): bounds(s, solid) for kit in (*self.kits, shelf)
                 for s in kit.parts.values() for j, solid in enumerate(s.solids)}
        p = self.panel
        for j, (i, n, _, _) in enumerate(self.added, self.start):
            key = p.name, j
            box = boxes[key]
            low, high = box[2]
            plate = 13 if box[0][1] < 0 else 31
            near = {k for k, other in boxes.items() if k != key and gap(box, other) < .1}
            self.assertEqual(near, {(p.name, plate)})
            # Cross the top plane strictly inside the convex plate bevel.
            self.assertTrue(-.4 < low < 0 < high < 1.1)
            _, _, f, m = p.solids[plate]
            rim = [local(*p.vertices[t]) for t in p.faces[f+m-1]]
            self.assertTrue(all(abs(z) < 1e-8 for _, _, z in rim))
            for a, b in zip(rim, rim[1:] + rim[:1]):
                self.assertTrue(all(area2([a[:2], b[:2], local(*v)[:2]]) > 0
                                    for v in p.vertices[i:i+n]))

    def test_print_and_lights(self):
        # C12 closeR and rightTop, C14 keyRows and C08 bank, in model mm.
        eyes = [local(*eye) for eye in ((3108, -93, 2490), (3219, -170, 2668),
                                       (3185, -196, 2453), (3171, -184, 2562))]
        for solid in self.panel.solids[13:57]:
            _, _, f, n = solid
            tag = self.panel.patches[f+n-1][1]
            if tag in (None, 'fastener', 'slot'):
                continue
            cap = bounds(self.panel, solid)
            for addition in self.added:
                box = bounds(self.panel, addition)
                top = box[2][1]
                for u, v, h in eyes:
                    # Extend the footprint away from the eye onto the cap plane.
                    t = max(0, (top - cap[2][1]) / (h - top))
                    cover = [(min(a, a + t*(a-c)), max(b, b + t*(b-c)))
                             for (a, b), c in zip(box, (u, v))]
                    self.assertGreater(gap(cap, cover), .2, tag)


if __name__ == '__main__':
    unittest.main()
