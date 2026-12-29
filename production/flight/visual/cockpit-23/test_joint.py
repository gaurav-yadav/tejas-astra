"""In-memory V89 pan checks against the C19 geometry retained by V88."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'cockpit-19')]
import flanks
import forms
import gaiter
import geometry
import pan_joint
import planes


WELLS = ('Footwell_L', 'Footwell_R')
ARRAYS = ('vertices', 'faces', 'patches', 'uvs', 'smooth', 'solids')


def points(shape, solid):
    i, n, _, _ = shape.solids[solid]
    return np.asarray(shape.vertices[i:i+n])


class PanJoint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kit, *nearby = flanks.parts()
        cls.before = deepcopy(cls.kit)
        pan_joint.apply(cls.kit)
        # C19 supplies the boot. Include its inherited centre plinth as well.
        surround = geometry.Kit({})
        gaiter.build(surround)
        cls.neighbours = [s for kit in [cls.kit, *nearby] for s in kit.parts.values()]
        cls.neighbours.append(surround.parts['SM_TJ_In_GripPlinth'])

    def test_append_only(self):
        self.assertEqual(self.kit.parts.keys(), self.before.parts.keys())
        self.assertEqual(self.kit.tiles(), self.before.tiles())
        for name, old in self.before.parts.items():
            part = self.kit.parts[name]
            self.assertEqual(part.name, old.name)
            if name not in WELLS:
                self.assertEqual(vars(part), vars(old), name)
                continue
            for field in ARRAYS:
                saved = getattr(old, field)
                self.assertEqual(getattr(part, field)[:len(saved)], saved, (name, field))
            self.assertEqual(len(part.solids) - len(old.solids), 3)
            self.assertLessEqual(part.triangles() - old.triangles(), 128)
            self.assertTrue(set(part.patches) <= set(old.patches))

    def test_mirrored_winding_and_uvs(self):
        left, right = (self.kit.parts[k] for k in WELLS)
        self.assertEqual(left.vertices, [(x, -y, z) for x, y, z in right.vertices])
        self.assertEqual(left.solids, right.solids)
        start = len(self.before.parts[left.name].faces)
        self.assertEqual(left.patches[start:], right.patches[start:])
        self.assertEqual(left.smooth[start:], right.smooth[start:])
        for field in ('faces', 'uvs'):
            self.assertEqual(getattr(left, field)[start:],
                             [loop[::-1] for loop in getattr(right, field)[start:]])

    def test_closed_and_mapped(self):
        for name in WELLS:
            well = self.kit.parts[name]
            start = len(self.before.parts[name].solids)
            for i, n, k, m in well.solids[start:]:
                faces = well.faces[k:k+m]
                edges = Counter((a, b) for f in faces for a, b in zip(f, f[1:] + f[:1]))
                self.assertEqual({a for a, b in edges}, set(range(i, i+n)))
                self.assertTrue(all(a != b and edges[b, a] == 1 for a, b in edges))
                self.assertEqual(n - len(edges)//2 + m, 2)
                self.assertGreater(forms.volume6(well.vertices, faces), 0)
                for face, uv in zip(faces, well.uvs[k:k+m], strict=True):
                    # Test the cap fans in both windings, including the shallow V.
                    p = np.asarray([well.vertices[v] for v in face])
                    triangles = np.cross(p[1:-1] - p[0], p[2:] - p[0])
                    self.assertTrue((triangles @ triangles.sum(axis=0) > 1e-9).all())
                    self.assertEqual(len(face), len(uv))
                    self.assertTrue(all(0 <= a <= 1 for p in uv for a in p))
                    u, v = np.asarray(uv).T
                    self.assertGreater(abs(u @ np.roll(v, 1) - v @ np.roll(u, 1)), 1e-9)

    def test_seated_only_in_own_tray(self):
        # Separation on even one axis rules out contact, including between
        # the new solids themselves. Use individual bounds for every shell.
        bounds = {}
        for shape in self.neighbours:
            for index in range(len(shape.solids)):
                xyz = points(shape, index)
                bounds[shape.name, index] = xyz.min(axis=0), xyz.max(axis=0)
        for name in WELLS:
            well = self.kit.parts[name]
            _, _, first, count = well.solids[0]
            top = np.asarray([well.vertices[i] for i in well.faces[first+count-1]])
            self.assertTrue((top[:, 2] == 2143.).all())
            for index in range(len(self.before.parts[name].solids), len(well.solids)):
                lo, hi = bounds[name, index]
                xyz = points(well, index)
                # The entire footprint must sit inside the flat convex top.
                for a, b in zip(top, np.roll(top, -1, axis=0)):
                    self.assertTrue((np.cross(b-a, xyz-a)[:, 2] > 0).all())
                self.assertLess(2137.5, lo[2])
                self.assertLess(lo[2], 2143.)
                self.assertGreater(hi[2], 2143.)
                self.assertLess(hi[2], 2143.30)
                self.assertTrue((abs(xyz[:, 2] - 2143.) > .05).all())
                for key, (low, high) in bounds.items():
                    if key not in ((name, index), (name, 0)):
                        self.assertGreater(np.maximum(low-hi, lo-high).max(), 1.,
                                           ((name, index), key))
        self.assertEqual(planes.overlaps(*(self.kit.parts[k] for k in WELLS), min_mm2=0), [])

    def test_joint_and_recesses(self):
        for name in WELLS:
            well = self.kit.parts[name]
            joint, inner, outer = (points(well, i) for i in (-3, -2, -1))
            self.assertGreater(np.ptp(joint[:, 1]), 100.)
            self.assertLess(np.ptp(joint[:, 0]), 1.6)
            self.assertGreater(joint[:, 0].min() - points(well, 1)[:, 0].max(), 5.)
            _, _, k, m = well.solids[-3]
            valley = [f for f in range(k, k+m) if well.patches[f] == ('black', None)]
            self.assertEqual(len(valley), 2)
            crease = set(well.faces[valley[0]]) & set(well.faces[valley[1]])
            self.assertEqual(len(crease), 2)
            for v in crease:
                self.assertTrue(2143. < well.vertices[v][2] < joint[:, 2].max())
            self.assertTrue(1. < inner[:, 0].mean() - outer[:, 0].mean() < 3.)
            for i in (-2, -1):
                _, _, k, m = well.solids[i]
                cap = k+m-1
                self.assertEqual(well.patches[cap], ('darkmetal', 'slot'))
                z = max(well.vertices[v][2] for v in well.faces[cap])
                self.assertGreater(points(well, i)[:, 2].max() - z, .15)

    def test_refuse_second_pass_before_editing_either_side(self):
        mixed = deepcopy(self.before)
        mixed.parts['Footwell_R'] = deepcopy(self.kit.parts['Footwell_R'])
        with self.assertRaises(ValueError):
            pan_joint.apply(mixed)
        self.assertEqual(vars(mixed.parts['Footwell_L']), vars(self.before.parts['Footwell_L']))


if __name__ == '__main__':
    unittest.main()
