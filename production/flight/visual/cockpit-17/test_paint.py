"""V86 finish checks on synthetic, unpadded V85 crops in PNG row order."""
from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
VISUAL = HERE.parent
sys.path[:0] = [str(HERE), str(VISUAL / 'cockpit-15'), str(VISUAL / 'cockpit-11')]
import ink
import lap_finish
import patina
import sidelight
import weave
import rim_maps


def tiles(h, w, dye=(91, 105, 113), rough=143):
    # Strided atlas views, with three relief levels and a nonzero metal sentinel.
    rgb, surface = (np.full((h, w + 2, 3), value, np.uint8)[:, 1:-1]
                    for value in (dye, (128, rough, 12)))
    surface[:, ::3, 0] = 124
    surface[:, 2::3, 0] = 132
    return rgb, surface


class PaintTests(unittest.TestCase):
    def test_passive_marks_respect_the_substrate(self):
        for name, height in [('dialUpper', 158), ('dialLower', 146)]:
            with self.subTest(name=name):
                blank = np.full((height, 324, 3), 29, dtype=np.uint8)
                np.testing.assert_array_equal(ink.adjust(name, blank), blank)
                mixed = np.full_like(blank, 129)
                prior = mixed.copy()
                after = ink.adjust(name, mixed)
                self.assertFalse(np.shares_memory(after, mixed))
                np.testing.assert_array_equal(mixed, prior)
                np.testing.assert_array_equal(after, ink.adjust(name, mixed))
                np.testing.assert_array_equal(after[:, [0, -1]], mixed[:, [0, -1]])
                np.testing.assert_array_equal(after[[0, -1]], mixed[[0, -1]])
                self.assertTrue(0 < np.count_nonzero(np.any(after != mixed, axis=2)) < 1200)
                with self.assertRaises(ValueError):
                    ink.adjust(name, mixed[1:])
        with self.assertRaises(ValueError):
            ink.adjust('filters', blank)

    def changes(self, paint, pair, *tags):
        saved = [a.copy() for a in pair]
        result = paint(*tags, *pair)
        for src, old in zip(pair, saved, strict=True):
            np.testing.assert_array_equal(src, old)
            old.setflags(write=False)
        repeat = paint(*tags, *saved)
        self.assertFalse(np.shares_memory(*result))
        for old, new, again in zip(saved, result, repeat, strict=True):
            self.assertEqual((new.shape, new.dtype), (old.shape, np.uint8))
            self.assertFalse(any(np.shares_memory(new, src) for src in (*pair, again)))
            np.testing.assert_array_equal(new, again)
            np.testing.assert_array_equal(new[[0, -1]], old[[0, -1]])
            np.testing.assert_array_equal(new[:, [0, -1]], old[:, [0, -1]])
        return tuple(np.subtract(a, b, dtype=np.int16) for a, b in zip(result, saved))

    def test_pan_cloth_and_stitches(self):
        dye, finish = self.changes(weave.seat, tiles(576, 896, (36, 39, 36), 200), 'pan')
        # Independent C10 stitch footprints, including both inserts and forward returns.
        protected = np.ones((576, 896), bool)
        protected[84:386, 341:555] = False
        protected[238:, 446:450] = True
        for side in (protected, protected[:, ::-1]):
            side[245:331, 375:401] = True
            side[86:157, 372:385] = True
        for delta in (dye, finish):
            self.assertFalse(delta[protected].any())
        self.assertTrue(((dye >= (-13, -13, -10)) & (dye <= 0)).all())
        self.assertTrue((dye[180:220, 406:490] < 0).all())
        self.assertFalse(finish[..., 2].any())
        for channel in (0, 1):
            self.assertEqual(set(np.unique(finish[..., channel])), {-4, 0, 4})

    def test_lap_folds_follow_source(self):
        self.assertCountEqual(weave.TAGS, ('pan', 'lap:L', 'lap:R'))
        for side in 'LR':
            with self.subTest(side=side):
                rgb, surface = tiles(464, 160, (48, 51, 45), 184)
                bright, dark = (40, 120) if side == 'L' else (120, 40)
                rgb[:, bright-40:bright+40] = (78, 81, 75)
                rgb[240, dark] = (252, 255, 249)
                rgb[280, dark] = (93, 96, 90)  # A lone bright yarn is still in the trough.
                dye, finish = self.changes(weave.seat, (rgb, surface), 'lap:' + side)
                self.assertFalse(finish.any())
                self.assertTrue(((dye >= 0) & (dye <= (20, 16, 16))).all())
                self.assertTrue((dye[200, bright] > dye[200, dark]).all())
                self.assertTrue((dye[200, dark] > dye[1, dark]).all())
                np.testing.assert_array_equal(dye[240, dark], (3, 0, 6))
                np.testing.assert_array_equal(dye[280, dark], dye[200, dark])

    def test_round_print_fringe_and_lip(self):
        rgb, surface = tiles(296, 296, (24, 27, 27), 124)
        y, x = np.ogrid[:296, :296]
        radius = np.hypot(x - 147.5, y - 147.5)
        protected = radius >= 145.5
        for channel, level in enumerate((48, 159, 222)):
            row, col = 80 + channel * 64, 110 + channel * 24
            rgb[row, col, channel] = level
            rgb[row + 3, col] = (33, 36, 33)
            protected |= (y - row)**2 + (x - col)**2 <= 9
        dye, finish = self.changes(lap_finish.adjust, (rgb, surface))
        self.assertFalse(dye[protected].any() or finish[protected].any())
        self.assertFalse(finish[..., (0, 2)].any())
        self.assertTrue(((dye <= 0) & (rgb + dye >= (4, 5, 7))).all())
        rough = finish[..., 1]
        self.assertTrue(((rough >= 0) & (rough <= 118)).all())
        face = (radius <= 141.5) & ~protected
        self.assertTrue((dye[face] <= -14).all())
        self.assertTrue((rough[face] >= 106).all())
        self.assertTrue((np.diff(rough[148, 120:123]) > 0).all())

    def test_liner_roughness_and_handedness(self):
        for kind, key, _, _, w, h in rim_maps.layout():
            with self.subTest(kind=kind, side=key):
                dye, finish = self.changes(patina.adjust, tiles(h, w), kind, key)
                self.assertFalse(dye.any() or finish[..., (0, 2)].any())
                wear = -finish[..., 1]
                limit = {'wall': 17, 'edge': 8}.get(kind, 0)
                self.assertTrue(((wear >= 0) & (wear <= limit)).all())
                if kind == 'wall':
                    # Opposite strong folds in PNG rows, with three untouched washer cores.
                    strong, weak = (87, 126) if key == 'L' else (126, 87)
                    self.assertGreater(wear[strong, 48:55].max(), wear[weak, 48:55].max())
                    self.assertTrue(wear[:, 96:98].any())
                    allowed = np.zeros((h, w), bool)
                    allowed[:, 47:56] = allowed[:, 96:98] = True
                    for row in (83, 123, 163):
                        allowed[row-7:row+8, 67:96] = True
                        self.assertFalse(wear[row-3:row+4, 75:88].any())
                        self.assertTrue(wear[row-7:row+8, 67:96].any())
                    self.assertFalse(wear[~allowed].any())
                    # C11 ledge panel joins fall on different rows on each side.
                    for row in ((194, 413) if key == 'L' else (212, 433)):
                        self.assertFalse(wear[row-2:row+3].any())
                elif kind == 'edge':
                    self.assertTrue(wear[:, 152:156].any())
                    self.assertFalse(wear[:, :152].any() or wear[:, 156:].any())

    def test_bolster_ends_and_turned_edge(self):
        for tag,last,back in (('bolster:L',333,371),('bolster:R',331,367)):
            with self.subTest(tile=tag):
                pair=tiles(512,704,(45,50,43),200)
                dye,finish=self.changes(sidelight.adjust,pair,tag)
                for field in (dye,finish):
                    self.assertFalse(field[:39].any() or field[back:].any())
                    self.assertFalse(field[:,:125].any() or field[:,last:].any())
                    self.assertTrue(field[90:288,190:288].any())
                self.assertFalse(finish[...,2].any())
                self.assertTrue((dye<=0).all())
                self.assertTrue((dye==dye[...,0:1]).all())
                self.assertLessEqual(abs(finish[...,0]).max(),12)
                self.assertLessEqual(abs(finish[...,1]).max(),8)

    def test_reject_wrong_cores(self):
        for paint, tags, shape in ((sidelight.adjust, ('bolster:L',), (512,704)),
                                   (weave.seat, ('pan',), (576, 896)),
                                   (weave.seat, ('lap:L',), (464, 160)),
                                   (lap_finish.adjust, (), (296, 296)),
                                   (patina.adjust, ('wall', 'R'), (604, 204)),
                                   (patina.adjust, ('edge', None), (65, 178))):
            rgb, surface = tiles(*shape)
            with self.subTest(paint=paint.__module__, tags=tags):
                for bad in (rgb[1:], rgb[..., :2], rgb.astype(np.float32)):
                    with self.assertRaises(ValueError):
                        paint(*tags, bad, surface)
                    with self.assertRaises(ValueError):
                        paint(*tags, rgb, bad)
                with self.assertRaises(ValueError):
                    paint(*tags, rgb[1:], surface[1:])
        with self.assertRaises(ValueError):
            weave.seat('web:L', *tiles(464, 160))
