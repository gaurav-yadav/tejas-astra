"""Offline C10 upper-seat checks. Upper installs the shared artist import paths."""
from itertools import combinations

import upper
import seat_atlas
import test_geometry as c09


class UpperSeatTests(c09.GeometryTests):
    # Inherit only the closed-solid and face/UV checks from C09.
    @classmethod
    def setUpClass(cls):
        cls.kit = upper.UpperSeat()

    def test_kit(self):
        self.assertCountEqual(self.kit.parts, upper.NAMES)
        for name, shape in self.kit.parts.items():
            with self.subTest(part=name):
                self.assertTrue(shape.solids)
                self.assertEqual(len(shape.faces), len(shape.smooth))
                if name.endswith(('_L', '_R')):
                    # V82 root-space bounds put left on positive Y.
                    sign = 1 if name.endswith('_L') else -1
                    self.assertGreater(min(sign * y for _, y, _ in shape.vertices), 0)

    def test_side_swatches(self):
        for side in 'LR':
            for part, kind, tag in (('ShoulderPad', 'olive', 'pad'),
                                    ('In_NeckFold', 'webbing', 'neck')):
                name = f'SM_TJ_{part}_{side}'
                with self.subTest(part=name):
                    self.assertIn((kind, f'{tag}:{side}'), self.kit.parts[name].patches)

    def test_palette(self):
        tiles = list(seat_atlas.layout(self.kit))
        self.assertEqual(tiles, list(seat_atlas.layout(self.kit)))
        self.assertCountEqual([(kind, tag) for kind, tag, *_ in tiles], self.kit.tiles())
        pad = seat_atlas.PAD
        self.assertGreater(pad, 0)
        boxes = []
        for kind, tag, x, y, w, h in tiles:
            with self.subTest(tile=(kind, tag)):
                self.assertTrue(all(isinstance(t, int) for t in (x, y, w, h)))
                self.assertGreater(min(w, h), 0)
                box = x - pad, y - pad, x + w + pad, y + h + pad
                self.assertTrue(all(0 <= t <= seat_atlas.SIZE for t in box), box)
                boxes.append(box)
        for a, b in combinations(boxes, 2):
            self.assertTrue(a[2] <= b[0] or b[2] <= a[0] or
                            a[3] <= b[1] or b[3] <= a[1], (a, b))
