"""V91 right bolster and binding checks on the inherited seat Kit, in mm."""
from collections import defaultdict
from copy import deepcopy
from itertools import pairwise
import unittest

import sight
import profile_right as profile


class RightProfile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = sight.inherited()
        cls.after = deepcopy(cls.before)
        profile.apply(cls.after)

    def test_only_right_pair_positions_change(self):
        self.assertEqual(self.before.parts.keys(), {'SM_TJ_Bolster_R', 'SM_TJ_In_SideHem_R'})
        self.assertEqual(self.after.parts.keys(), self.before.parts.keys())
        for name, old in self.before.parts.items():
            new = self.after.parts[name]
            for field in ('name', 'solids', 'faces', 'patches', 'uvs', 'smooth'):
                self.assertEqual(getattr(new, field), getattr(old, field), (name, field))
            for p, q in zip(old.vertices, new.vertices, strict=True):
                x, y, z = p
                if x <= 3020 or z <= 2270:
                    self.assertEqual(q, p, name)
                    continue
                self.assertEqual(q[0], x)
                self.assertTrue(y < q[1] < -164, (name, p, q))
                self.assertTrue(2270 < q[2] < z, (name, p, q))

    def test_upper_sections_compress_without_folding(self):
        sections = defaultdict(list)
        for name, old in self.before.parts.items():
            new = self.after.parts[name]
            for (x, _, z), (_, _, height) in zip(old.vertices, new.vertices, strict=True):
                if x > 3020 and z > 2270:
                    sections[x].append((z, height))

        previous_drop = 0
        for x, section in sorted(sections.items()):
            with self.subTest(x=x):
                # Include the fixed seam and the full crown height even where
                # the rounded nose ends below the crown.
                crown = profile.move(x, -164, 2350)[2]
                drop = 2350 - crown
                self.assertGreater(drop, previous_drop)
                previous_drop = drop
                section.extend([(2270, 2270), (2350, crown)])
                for (z0, h0), (z1, h1) in pairwise(sorted(section)):
                    self.assertGreater(h1, h0)
                    self.assertLessEqual(h1 - h0, z1 - z0)
        self.assertAlmostEqual(previous_drop, 38)

    def test_hem_and_both_cords_keep_their_relief(self):
        # A sideways tilt changed cord contacts at the hem end. All layers
        # above 2350 share one drop per station, regardless of lateral position.
        for name, old in self.before.parts.items():
            new = self.after.parts[name]
            for start, count, face, _ in old.solids:
                with self.subTest(layer=old.patches[face]):
                    for i in range(start, start + count):
                        x, y, z = old.vertices[i]
                        if x <= 3020 or z <= 2270:
                            continue
                        _, new_y, height = new.vertices[i]
                        level = min(z, 2350)
                        drop = level - profile.move(x, -164, level)[2]
                        self.assertAlmostEqual(z - height, drop)
                        # At full drop the span about the inner edge shrinks by 18%.
                        self.assertAlmostEqual((new_y - y) / (-164 - y), .18 * drop / 38)

    def test_reject_second_application(self):
        retry = deepcopy(self.after)
        with self.assertRaises(ValueError):
            profile.apply(retry)
        for name, part in self.after.parts.items():
            self.assertEqual(retry.parts[name].vertices, part.vertices, name)


if __name__ == '__main__':
    unittest.main()
