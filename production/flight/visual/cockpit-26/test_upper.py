"""V90 upper right lining checks in the flat artist frame, without Blender."""
from collections import Counter
from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'cockpit-08'), str(HERE.parent / 'cockpit-18')]
import forms
import planes
import upper_channel


class UpperChannel(unittest.TestCase):
    def setUp(self):
        self.shape = forms.Shape('Upper')
        upper_channel.apply(forms.Part(self.shape, lambda x, y, z: (x, y, z)))
        self.xyz = np.asarray(self.shape.vertices)

    def test_existing_faces_keep_their_finish(self):
        other = forms.Shape('Append')
        part = forms.Part(other, lambda x, y, z: (x, y, z))
        part.box(-6, 0, 0, 2, 2, 2, 'metal')
        old = other.patches.copy()
        upper_channel.apply(part)
        self.assertEqual(other.patches, old + self.shape.patches)

    def test_relief_and_clearances(self):
        finishes = {(s, None) for s in ('graphite', 'ash', 'metal')}
        self.assertEqual(set(self.shape.patches), finishes)
        self.assertTrue((self.xyz.min(0) >= [2, -10.4, -1.5]).all())
        self.assertTrue((self.xyz.max(0) <= [34 * 4.55, 10.4, 5]).all())
        layout = Counter()
        for i, n, j, m in self.shape.solids:
            points = self.xyz[i:i+n]
            lo, hi = points.min(0), points.max(0)
            self.assertLessEqual(lo[2], -1)
            self.assertGreaterEqual(hi[2], .8)
            if hi[2] > 2.6:
                self.assertGreaterEqual(hi[2], 4)
                self.assertLess(hi[0] - lo[0], hi[1] - lo[1])
                layout['rib'] += 1
            elif hi[1] - lo[1] > 10:
                self.assertEqual(set(self.shape.patches[j:j+m]), finishes)
                layout['field'] += 1
            else:
                self.assertEqual(set(self.shape.patches[j:j+m]), {('graphite', None)})
                layout['shoulder'] += 1
            # Distance to the entire projected bounding box covers faces too.
            for x, radius in ((-6.12, 6), (95.88, 7)):
                centre = np.array([x, -1.5])
                nearest = centre.clip(lo[:2], hi[:2])
                self.assertGreaterEqual(np.linalg.norm(centre - nearest), radius)
        self.assertEqual(layout, dict(field=2, shoulder=2, rib=1))
        self.assertEqual(planes.overlaps(self.shape, min_mm2=0), [])

    def test_closed_lofts_and_bevel_room(self):
        for i, n, j, m in self.shape.solids:
            faces = self.shape.faces[j:j+m]
            edges = Counter((a, b) for f in faces for a, b in zip(f, f[1:] + f[:1]))
            self.assertEqual({a for a, b in edges}, set(range(i, i+n)))
            self.assertTrue(all(edges[b, a] == 1 for a, b in edges))
            self.assertEqual(n - len(edges)//2 + m, 2)
            self.assertGreater(forms.volume6(self.shape.vertices, faces), 0)
            for face in faces:
                p = self.xyz[list(face)]
                e = np.roll(p, -1, axis=0) - p
                self.assertGreater(np.linalg.norm(e, axis=1).min(), .5)
                self.assertLessEqual(abs(e[:, 0]).max(), 25)
                # Strictly convex, planar loops before the caller bends them.
                turns = np.cross(e, np.roll(e, -1, axis=0))
                self.assertTrue((turns @ turns[0] > 0).all())
                self.assertLess(abs((p - p[0]) @ turns[0]).max(), 1e-7)


if __name__ == '__main__':
    unittest.main()
