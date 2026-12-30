"""V90 right bow artwork in model mm, with the upper return tested before bending."""
from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'cockpit-08'), str(HERE.parent / 'cockpit-18')]
import elbow
import forms
import inner_edge
import planes
import upper_channel


class Loft:
    """Read the rings and outward face planes of a capped forms.Part loft."""

    def __init__(self, shape, solid):
        i, n, j, m = solid
        self.xyz = np.asarray(shape.vertices[i:i+n])
        self.patches = shape.patches[j:j+m]
        faces = shape.faces[j:j+m]
        self.rings = self.xyz.reshape(-1, len(faces[0]), 3)
        triangles = [(f[0], b, c) for f in faces for b, c in zip(f[1:], f[2:])]
        a, b, c = self.xyz[np.asarray(triangles) - i].transpose(1, 0, 2)
        normals = np.cross(b-a, c-a)
        self.normals = normals / np.linalg.norm(normals, axis=1, keepdims=True)
        self.offsets = (a * self.normals).sum(axis=1)

    def inset(self, ring):
        # Strictly behind every outward triangle, including the chamfers.
        # This is a sufficient test for a buried end even on the tapered shelf.
        return (self.offsets - ring @ self.normals.T).min()

    def gap(self, points, *, first=True):
        """Lower bound on separation along the chosen cap's outward normal."""
        axis = self.normals[0 if first else -1]
        return (points @ axis).min() - (self.xyz @ axis).max()


class RightFitting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shape = forms.Shape('Lower')
        elbow.apply(forms.Part(cls.shape, elbow.local))
        parts = [Loft(cls.shape, solid) for solid in cls.shape.solids]
        cls.back, cls.plate, cls.collar, *cls.screws = parts[:-5]
        cls.stem, cls.shelf, cls.lip, *cls.heads = parts[-5:]

    def test_plate_and_screw_seating(self):
        self.assertEqual(len(self.screws), 4)
        self.assertGreater(self.back.inset(self.plate.rings[0]), .5)
        for i, part in enumerate([self.collar, *self.screws]):
            with self.subTest(fitting=i):
                self.assertGreater(self.plate.inset(part.rings[0]), .5)
                self.assertGreater(self.plate.gap(part.rings[-1], first=False), 1.)
        self.assertEqual(planes.overlaps(self.shape, min_mm2=0), [])

    def test_lower_inner_screw_clears_tilted_shelf(self):
        # The boxes overlap. Project both complete meshes onto the shelf cap
        # normal so the screw's widest ring and the shelf bevel both count.
        gaps = [self.shelf.gap(screw.xyz) for screw in self.screws]
        self.assertEqual(np.argmin(gaps), 2)  # moved lower inner screw
        self.assertGreater(min(gaps), 1.5, gaps)

    def test_curved_support_joins_collar_to_shelf(self):
        rings = self.stem.rings
        self.assertGreater(self.collar.inset(rings[0]), .5)
        self.assertGreater(self.shelf.inset(rings[-1]), .5)
        # The curve projects towards the seat, then turns down to the shelf.
        x, _, z = rings.mean(axis=1).T
        self.assertTrue((np.diff(z) <= 1e-6).all())
        self.assertGreater(x[0] - x[-1], 12.)
        self.assertGreater(z[0] - z[-1], 24.)
        # Most of the projection must happen in the upper half of the bend.
        upper = z > (z[0] + z[-1]) / 2
        self.assertGreater(x[0] - x[upper].min(), .8 * (x[0] - x[-1]))

    def test_shelf_lip_and_two_exposed_heads(self):
        self.assertGreater(self.shelf.inset(self.lip.rings[0]), .5)
        self.assertGreater(self.shelf.gap(self.lip.rings[-1], first=False), 2.)
        for head in self.heads:
            self.assertGreater(self.shelf.inset(head.rings[0]), .5)
            self.assertGreater(self.shelf.gap(head.rings[-1]), 1.5)
            self.assertEqual(set(head.patches[:-1]), {('metal', None)})
            self.assertEqual(head.patches[-1], ('ash', None))
        left, right = sorted(self.heads, key=lambda h: h.xyz[:, 1].mean())
        foot = self.stem.rings[-1, :, 1]
        self.assertLess(left.xyz[:, 1].max(), foot.min())
        self.assertGreater(right.xyz[:, 1].min(), foot.max())


class InnerEdge(unittest.TestCase):
    def setUp(self):
        self.shape = forms.Shape('Upper')
        part = forms.Part(self.shape, lambda x, y, z: (x, y, z))
        upper_channel.apply(part)
        self.before = self.shape.patches.copy()
        self.channel = [Loft(self.shape, solid) for solid in self.shape.solids]
        inner_edge.apply(part)
        self.edge = Loft(self.shape, self.shape.solids[-1])

    def test_continuous_return_under_cross_rib(self):
        self.assertEqual(len(self.shape.solids), len(self.channel) + 1)
        self.assertEqual(self.shape.patches[:len(self.before)], self.before)
        edge = self.edge
        *fields, rib = self.channel
        self.assertGreater(edge.inset(rib.rings[0]), .3)
        for field in fields:
            self.assertGreater(field.xyz[:, 1].min() - edge.xyz[:, 1].max(), .35)
            self.assertLess(edge.xyz[:, 0].min(), field.xyz[:, 0].min())
            self.assertGreater(edge.xyz[:, 0].max(), field.xyz[:, 0].max())
        self.assertEqual(planes.overlaps(self.shape, min_mm2=0), [])

    def test_tapered_ends_and_bend_spacing(self):
        # Stay within the liner strip. Keep short spans for the caller's bend
        # and drop the crown at both ends while the base remains buried.
        edge = self.edge
        self.assertGreater(edge.xyz[:, 0].min(), 0.)
        self.assertLess(edge.xyz[:, 0].max(), 34 * 4.82)  # arch.surface stops at station 28
        self.assertLess(np.abs(edge.xyz[:, 1]).max(), 11.)
        steps = np.diff(edge.rings[:, 0, 0])
        self.assertTrue(((steps > 0) & (steps < 20)).all())
        heights = edge.rings[:, :, 2]
        self.assertTrue((heights.min(axis=1) < -2.).all())
        crown = heights.max(axis=1)
        self.assertGreater(crown[1:-1].min(), 2.8)
        self.assertGreater(crown[1:-1].min() - crown[[0, -1]].max(), 1.)
        self.assertEqual(set(edge.patches), {(m, None) for m in ('graphite', 'ash', 'metal')})


if __name__ == '__main__':
    unittest.main()
