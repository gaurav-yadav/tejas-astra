"""Run from the project root with .venv/bin/python -B production/flight/visual/cockpit-21/test_drape.py"""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
VISUAL = ROOT / 'production/flight/visual'
sys.path[:0] = [str(VISUAL / ('cockpit-' + c)) for c in ('15', '12', '09', '08')]
import drape
import forms
import gaiter
import handgrip
import supple


def triangles(faces, diagonal):
    """Fan the convex caps and test both possible splits of the side quads."""
    result = []
    for face in faces:
        if diagonal and len(face) == 4:
            face = face[1:] + face[:1]
        result.extend((face[0], a, b) for a, b in zip(face[1:], face[2:]))
    return np.array(result)


def dot(a, b):
    return (a*b).sum(axis=-1)


def normals(points):
    a, b, c = points.transpose(1, 0, 2)
    cross = np.cross(b-a, c-a)
    size = np.linalg.norm(cross, axis=1)
    return cross / size[:, None], size


def saved_vertices(shape, view, poses):
    """Apply only the recorded V85 change from neutral, in model mm."""
    rest = poses['clearance.day']
    # C09 study.DETAIL gives the neutral camera in the aircraft frame.
    # The parked capture has the same axes with a translated origin.
    origin = np.asarray(rest['settings']['pose'])[:3, 3] - (3.181, -.162, 2.348)
    np.testing.assert_allclose(origin, (0., 0., -.266), atol=1.e-6)
    matrix = (np.asarray(poses[view + '.day']['moving'][shape.name])
              @ np.linalg.inv(rest['moving'][shape.name]))
    world = np.asarray(shape.vertices) + 1000*origin
    return world @ matrix[:3, :3].T + 1000*(matrix[:3, 3] - origin)


def quad_normals(vertices):
    """Area-weighted normals of the original quads, including the seam."""
    rings = vertices.reshape(17, 64, 3)
    lo, hi = rings[:-1], rings[1:]
    cross = np.cross(np.roll(hi, -1, axis=1) - lo, hi - np.roll(lo, -1, axis=1))
    return cross / np.linalg.norm(cross, axis=2, keepdims=True)


def turn(a, b):
    return np.degrees(np.arccos(np.clip(dot(a, b), -1., 1.)))


class DrapeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = supple.boot()
        cls.new = drape.boot()
        cls.base = np.asarray(cls.old.vertices)
        cls.full = np.asarray(cls.new.vertices)

    def test_exact_parent_and_blend(self):
        self.assertEqual(vars(drape.boot(0)), vars(self.old))
        self.assertEqual(vars(drape.boot(1)), vars(self.new))
        for bad in (-.01, 1.01, np.inf, np.nan):
            self.assertRaises(ValueError, drape.boot, bad)
        for amount in (.25, .5, .75):
            expected = self.base + amount*(self.full-self.base)
            np.testing.assert_allclose(drape.boot(amount).vertices, expected, rtol=0, atol=1.e-9)

    def test_identity_and_contacts(self):
        self.assertEqual(drape.NAME, 'SM_TJ_In_Boot')
        self.assertEqual(self.new.solids, [(0, 1088, 0, 1026)])
        self.assertEqual(self.new.triangles(), 2172)
        for field in ('name', 'faces', 'uvs', 'smooth', 'patches', 'solids'):
            self.assertEqual(getattr(self.new, field), getattr(self.old, field), field)
        changed = np.flatnonzero((self.base != self.full).any(1))
        self.assertEqual(set(changed // 64), set(range(3, 9)))
        np.testing.assert_array_equal(self.full[:, :2], self.base[:, :2])
        self.assertTrue((self.full[:, 2] <= self.base[:, 2]).all())
        heights = self.full[:, 2].reshape(17, 64)
        self.assertGreater(np.diff(heights[2:10], axis=0).min(), .9)
        drop = (self.base - self.full)[:, 2].reshape(17, 64)
        self.assertGreater(drop[6, 26], drop[6, 47] + .8)
        self.assertGreater(drop[6, 47], 2.5)

    def test_base_clearance(self):
        plinth = forms.Shape('SM_TJ_In_GripPlinth')
        gaiter._plinth(forms.Part(plinth, lambda x, y, z: (x, y, z)))
        top = max(z for x, y, z in plinth.vertices)
        # Include the stationary lower edge of every face incident to the edit.
        old, new = (p[2*64:10*64, 2].min() - top for p in (self.base, self.full))
        self.assertEqual(new, old)
        self.assertGreater(new, 0)

    def test_orientation_and_softness(self):
        self.assertGreater(forms.volume6(self.new.vertices, self.new.faces), 0)
        for diagonal in (0, 1):
            indices = triangles(self.new.faces[1+2*64:1+9*64], diagonal)
            old, before = normals(self.base[indices])
            new, after = normals(self.full[indices])
            self.assertGreater(dot(new, old).min(), np.cos(np.deg2rad(30)))
            self.assertGreater((after/before).min(), .6)
            self.assertLess((after/before).max(), 1.7)
            # Keep the deepest tuck from reintroducing the old triangular pinch.
            self.assertGreater(dot(new[::2], new[1::2]).min(), np.cos(np.deg2rad(35)))

    def test_no_self_intersection(self):
        # Project the closed V85 shell onto a sphere about an interior point.
        # Positive orientation everywhere and exactly one sphere of coverage
        # exclude overlapping sheets. With fixed XY the signed determinants
        # vary linearly in amount, so they stay positive between endpoints.
        for diagonal in (0, 1):
            indices = triangles(self.new.faces, diagonal)
            for points in (self.base, self.full):
                rays = points[indices] - (3282, 0, 2198)
                rays /= np.linalg.norm(rays, axis=2, keepdims=True)
                a, b, c = rays.transpose(1, 0, 2)
                det = dot(a, np.cross(b, c))
                self.assertGreater(det.min(), 0)
                omega = 2*np.arctan2(det, 1 + dot(a, b) + dot(b, c) + dot(c, a))
                self.assertAlmostEqual(omega.sum(), 4*np.pi, places=9)

    def test_shaft_and_collar_clearance(self):
        captures = ROOT / 'production/evidence/cockpit-14/captures.json'
        data = json.loads(captures.read_text())
        self.assertTrue(data['aircraft']['after'].startswith('aafbb00e'))
        # All faces incident to the edit, including both fixed boundary rings.
        faces = self.old.faces[1+2*64:1+9*64]
        indices = np.vstack([triangles(faces, d) for d in (0, 1)])
        cloth = self.base[indices]
        np.testing.assert_array_equal(self.full[indices, :2], cloth[:, :, :2])
        self.assertTrue((self.full[indices, 2] <= cloth[:, :, 2]).all())
        rim = self.base[9*64:10*64]
        angles = np.arange(16)*np.pi/8
        axes = np.array([np.cos(angles), np.sin(angles)])
        extent = (cloth[:, :, :2] @ axes).max(1)
        for name, build in (('CentreGrip', handgrip._handle), ('BootBand', handgrip._band)):
            shape = forms.Shape('SM_TJ_In_' + name)
            build(forms.Part(shape, lambda x, y, z: (x, y, z)))
            splits = np.vstack([triangles(shape.faces, d) for d in (0, 1)])
            for view in ('clearance', 'pull', 'push', 'rollL', 'rollR'):
                with self.subTest(part=name, view=view):
                    points = saved_vertices(shape, view, data['pairs'])
                    other = points[splits]
                    # Lowering Z can only widen distances to triangles above.
                    # For all other pairs prove a horizontal separation larger
                    # than a known upper bound on the old minimum distance.
                    upper = np.linalg.norm(rim[:, None] - points, axis=2).min()
                    i, j = np.nonzero(cloth[:, :, 2].max(1)[:, None] >= other[:, :, 2].min(1))
                    if i.size:
                        start = (other[:, :, :2] @ axes).min(1)
                        self.assertGreater((start[j]-extent[i]).max(1).min(), upper)

    def test_diagonal_gathers(self):
        drop = (self.base - self.full)[:, 2].reshape(17, 64)
        for start, end in ((7, 21), (50, 60)):
            with self.subTest(sector=start):
                # Follow the deepest part of the fold up towards the band.
                path = drop[4:9, start:end].argmax(axis=1)
                self.assertTrue((np.diff(path) <= 0).all())
                self.assertGreaterEqual(path[0] - path[-1], 3)
        self.assertGreater(drop[6, 54], 4.)
        self.assertGreater(drop[6, 54], drop[6, 26])

    def test_panel_normals(self):
        before, after = map(quad_normals, (self.base, self.full))
        # Measure the six free ring bends independently on the two visible
        # sides. Check the transitions into the fixed rings separately.
        old = turn(before[2:8], before[3:9])
        new = turn(after[2:8], after[3:9])
        for columns in (np.arange(7, 36), np.arange(40, 67) % 64):
            self.assertLess(new[:, columns].mean(), .85 * old[:, columns].mean())
        self.assertLess(new.max(), 45.)
        self.assertLess(turn(after[1], after[2]).max(), 54.)
        self.assertLess(turn(after[8], after[9]).max(), 50.)
        sides = after[2:9]
        self.assertLess(turn(sides, np.roll(sides, 1, axis=1)).max(), 50.)

    def test_intermediate_elbows(self):
        # Triangle normals need not vary linearly with the vertex blend.
        faces = self.new.faces[1+2*64:1+9*64]
        for split in (0, 1):
            indices = triangles(faces, split)
            for amount in (.25, .5, .75):
                with self.subTest(split=split, amount=amount):
                    points = np.asarray(drape.boot(amount).vertices)
                    directions, _ = normals(points[indices])
                    self.assertLess(turn(directions[::2], directions[1::2]).max(), 35.)


if __name__ == '__main__':
    unittest.main()
