"""Run with .venv/bin/python -B production/flight/visual/cockpit-21/test_stitch.py.

Read the V87 extraction, exercise the core in memory, and leave both atlases
untouched. Evaluate the rendered finish separately.
"""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import unittest

import numpy as np
from PIL import Image

import vacant
from pan_stitch import adjust


TEXTURES = Path(__file__).resolve().parents[4] / 'build/Tejas-Mk1-V87/Textures'


def _core(name, digest):
    data = (TEXTURES / f'tj_c09_{name}.png').read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f'Unexpected V87 {name} atlas')
    with Image.open(BytesIO(data)) as image:
        if image.mode != 'RGB' or image.size != (2048, 2048):
            raise ValueError('Expected the original C09 sheet')
        # Keep the stride and read-only state of an actual atlas slice.
        return np.asarray(image)[10:586, 10:906]


def _contrast(values):
    # Compare rows three pixels apart after averaging nine columns. Also
    # measure the single-column differences that give the yarns definition.
    runs = np.lib.stride_tricks.sliding_window_view(values, 9, axis=1).mean(-1)
    return (runs[3:] - runs[:-3]).std(), np.diff(values, axis=1).std()


class PanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.colour = _core('seat', 'a821d859cd8702a7db8acad08536912357434fcbc32c12c51dab6c63bebd6aca')
        cls.surface = _core('surface', 'a9487f59c6365bfa316106494a6482b5cbe994a5844be9be453435eac9cc572f')
        cls.dye, cls.finish = adjust(cls.colour, cls.surface)
        cls.dc = cls.dye.astype(np.int16) - cls.colour
        cls.ds = cls.finish.astype(np.int16) - cls.surface

    def test_contract(self):
        source = self.colour.copy(), self.surface.copy()
        repeat = adjust(*source)
        self.assertFalse(np.shares_memory(*repeat))
        for old, original, result, again in zip(source, (self.colour, self.surface),
                                                 (self.dye, self.finish), repeat, strict=True):
            self.assertEqual((result.shape, result.dtype), ((576, 896, 3), np.uint8))
            self.assertFalse(any(np.shares_memory(again, a) for a in (*source, result)))
            np.testing.assert_array_equal(old, original)
            np.testing.assert_array_equal(result, again)
        for bad in (self.colour.T, self.colour[..., :2], self.colour.astype('f')):
            with self.assertRaises(ValueError):
                adjust(bad, self.surface)
            with self.assertRaises(ValueError):
                adjust(self.colour, bad)

    def test_footprint(self):
        changed = self.dc.any(axis=2) | self.ds.any(axis=2)
        allowed = np.zeros_like(changed)
        allowed[94:376, 347:549] = True
        allowed[237:, 445:451] = False  # centre run
        for side in (allowed, allowed[:, ::-1]):
            side[86:157, 372:385] = False  # short forward returns
        self.assertFalse(changed[~allowed].any())
        self.assertLess(changed.sum(), .08 * changed.size)
        self.assertFalse(self.ds[..., 2].any())
        self.assertFalse(np.diff(self.dc, axis=2).any())
        self.assertTrue(self.dc.min() >= -7 and self.dc.max() <= 10)
        self.assertTrue(set(np.unique(self.ds)) <= {-8, -4, 0, 4, 8})

    def test_inserts_and_original_threads(self):
        for step in (1, -1):
            dye, finish = self.dc[:, ::step, 0], self.ds[:, ::step]
            core = np.s_[255:321, 381:395]
            np.testing.assert_array_equal(dye[core], -5)
            self.assertFalse(finish[core].any())
            for x in (376, 398):
                band = np.s_[255:321, x:x + 2]
                raised = self.surface[:, ::step, 0][band] >= 144
                delta = dye[band]
                self.assertGreater(delta[raised].mean(), 2)
                self.assertFalse(delta[self.surface[:, ::step, 0][band] <= 127].any())
            # The dark centre should survive a 4x reduction in either patch.
            small = np.asarray(Image.fromarray(self.dye[:, ::step]).reduce(4), dtype=float)
            self.assertGreater(small[65:79, 103:109].mean() - small[65:79, 96:98].mean(), 3)

    def test_quieter_rows_keep_fine_grain(self):
        for area in (np.s_[120:216, 403:493], np.s_[255:322, 409:440], np.s_[255:322, 456:487]):
            for before, after in ((self.colour[area].mean(2), self.dye[area].mean(2)),
                                  (self.surface[area][..., 0].astype(float),
                                   self.finish[area][..., 0].astype(float))):
                run, fibre = _contrast(before)
                new_run, new_fibre = _contrast(after)
                self.assertTrue(.4 < new_run / run < .75)
                self.assertTrue(.9 < new_fibre / fibre < 1.1)
                self.assertLess(abs(after.mean() - before.mean()), .15)

    def test_turn_and_nonzero_metal(self):
        # A flat swatch isolates the single turn from the parent's cross rows.
        c = np.full_like(self.colour, (28, 30, 31))
        s = np.full_like(self.surface, (128, 208, 37))
        dye, finish = adjust(c, s)
        np.testing.assert_array_equal(finish[..., 2], 37)
        delta = dye[..., 0].astype(int) - 28
        self.assertFalse(delta[:220].any())
        for side in (delta, delta[:, ::-1]):
            for x, y in ((415, 225), (386, 225), (376, 238), (365, 252)):
                peak = side[210:270, x-2:x+3].clip(min=0).sum(axis=1)
                self.assertLessEqual(abs(210 + peak.argmax() - y), 2)
                self.assertGreater(peak.max(), 8)
            self.assertFalse(side[230:243, 390:445].any())


if __name__ == '__main__':
    unittest.main(verbosity=2)
