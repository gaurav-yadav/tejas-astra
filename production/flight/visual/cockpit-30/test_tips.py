"""Run with .venv/bin/python -B production/flight/visual/cockpit-30/test_tips.py.

Use the V91 artist kit and its extracted C08 pages. All changes stay in memory.
"""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'cockpit-29'))
import deck_fit as spec
import paint_tips
import satin
import tips


BANK = 'AftBank_R'
SATIN = ('cap', 'satin:tips')
LIGHT = 'tj_c08_light'


def stock_pairs(bank):
    # Identify the original strips independently of C30's solid and face IDs.
    # Another solid is entirely ivory, and several other caps have an index.
    for _, _, start, count in bank.solids:
        if bank.patches[start + count - 1] == ('cap', 'index'):
            strip = tuple(i for i in range(start, start + count)
                          if bank.patches[i] == ('ivory', None))
            if strip:
                yield strip


def parent_page(name):
    path = spec.ROOT / 'build/Tejas-Mk1-V91/Textures' / (name + '.png')
    data = path.read_bytes()
    if sha256(data).hexdigest() != spec.source()['maps']['C08'][name]:
        raise ValueError(f'Unexpected V91 page {name}')
    with Image.open(BytesIO(data)) as image:
        if image.size != (2048, 2048):
            raise ValueError(f'Unexpected V91 dimensions for {name}')
        return np.asarray(image)


def stock_swatches(page):
    plain = {kind: page[y:y+h, x:x+w] for kind, tag, x, y, w, h in spec.layout()
             if tag is None}
    return plain['cap'], plain['ivory']


class PaddleTips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = spec.prior.parts()[0]
        cls.old = cls.parent.parts[BANK]
        cls.new = spec.parts()[0].parts[BANK]
        cls.pairs = list(stock_pairs(cls.old))

    def test_fixed_silhouettes_and_only_eighteen_reassigned_faces(self):
        self.assertEqual(tips.NAME, BANK)
        self.assertEqual(len(self.pairs), 9)
        self.assertEqual(list(tips.indices(self.old)), self.pairs)
        edited = {i for pair in self.pairs for i in pair}
        self.assertEqual(len(edited), 18)
        for field in ('name', 'vertices', 'faces', 'solids', 'smooth'):
            self.assertEqual(getattr(self.old, field), getattr(self.new, field), field)
        for field in ('patches', 'uvs'):
            before, after = getattr(self.old, field), getattr(self.new, field)
            changed = {i for i, (a, b) in enumerate(zip(before, after, strict=True)) if a != b}
            self.assertEqual(changed, edited, field)
        self.assertEqual({self.new.patches[i] for i in edited}, {SATIN})

    def test_standalone_application_matches_deck_and_leaves_other_parts_alone(self):
        kit = deepcopy(self.parent)
        tips.apply(kit)
        self.assertEqual(kit.parts.keys(), self.parent.parts.keys())
        self.assertEqual(kit.tiles(), self.parent.tiles() | {SATIN})
        for name, part in kit.parts.items():
            expected = self.new if name == BANK else self.parent.parts[name]
            self.assertEqual(vars(part), vars(expected), name)

    def test_one_continuous_lane_per_paddle(self):
        for lane, (front, crown) in enumerate(self.pairs):
            with self.subTest(lane=lane):
                loops = []
                for face in (front, crown):
                    before, after = self.old.uvs[face], self.new.uvs[face]
                    self.assertEqual(len(after), 4)
                    # C08 samples pixel centres. Leave two unused columns at
                    # either edge of the lane and retain V91's UV orientation.
                    for (u, v), (s, t) in zip(before, after, strict=True):
                        self.assertEqual(t, v)
                        self.assertAlmostEqual(s * 125, 14 * lane + (2 if u == 0 else 11))
                    loops.append(dict(zip(self.new.faces[face], after, strict=True)))
                a, b = loops
                seam = a.keys() & b.keys()
                self.assertEqual(len(seam), 2)
                for vertex in seam:
                    self.assertEqual(a[vertex], b[vertex])

    def test_repeat_and_stale_last_strip_fail_before_any_edit(self):
        last = self.pairs[-1][-1]
        for case in ('repeat', 'material', 'span', 'layout'):
            with self.subTest(case=case):
                bank = deepcopy(self.new if case == 'repeat' else self.old)
                if case == 'material':
                    bank.patches[last] = ('cap', None)
                elif case == 'span':
                    bank.uvs[last] = [(u / 2, v) for u, v in bank.uvs[last]]
                elif case == 'layout':
                    bank.solids.pop()
                saved = deepcopy(vars(bank))
                with self.assertRaises(ValueError):
                    tips.apply(SimpleNamespace(parts={BANK: bank}))
                self.assertEqual(vars(bank), saved)

    def test_short_varied_bands_wrap_the_crown_and_end_on_the_front(self):
        cap, ivory = stock_swatches(parent_page('tj_c08_controls'))
        # Classify the sampled strip by its nearer V91 swatch. Average across
        # the ten mapped columns so an isolated grain cannot define a band.
        midpoint = (cap.mean() + ivory.mean()) / 2

        def bands(paint):
            return paint.reshape(126, 9, 14, 3)[:, :, 2:12].mean(axis=(2, 3))

        values = bands(satin.artwork()[0])
        pale = values > midpoint
        cap_low, cap_high = cap.mean(axis=2).min(), cap.mean(axis=2).max()
        self.assertLess(values.max(), ivory.mean())
        for lane, (front, _) in enumerate(self.pairs):
            with self.subTest(lane=lane):
                # V91 stores V upwards. PNG rows start at the crown.
                rows = [(1 - v) * 125 for _, v in self.new.uvs[front]]
                seam, foot = int(np.ceil(min(rows))), int(np.floor(max(rows)))
                self.assertTrue(pale[:seam+1, lane].all())
                self.assertTrue(cap_low <= values[foot, lane] <= cap_high)
                self.assertEqual(np.count_nonzero(np.diff(pale[:foot+1, lane])), 1)
        # At one physical row a shorter insert has already returned to cap
        # colour while a longer one is still pale. Grain alone cannot do this.
        varied = pale.any(axis=1) & (values <= cap_high).any(axis=1)
        self.assertTrue(varied.any(), 'No distinct short and long inserts')
        short = bands(satin.artwork(reach=.5)[0]) > midpoint
        self.assertTrue((short[0] & (short.sum(axis=0) < pale.sum(axis=0))).all())


class SatinAtlas(unittest.TestCase):
    def test_deterministic_colour_surface_and_height(self):
        shapes = ((126, 126, 3), (126, 126, 3), (126, 126))
        for shape, first, second in zip(shapes, satin.artwork(), satin.artwork(), strict=True):
            self.assertEqual((first.shape, first.dtype), (shape, np.uint8))
            self.assertFalse(np.shares_memory(first, second))
            np.testing.assert_array_equal(first, second)

    def test_material_channels_stay_within_v91_cap_and_ivory_ranges(self):
        for key, core in zip(spec.FILES, satin.artwork(), strict=True):
            with self.subTest(page=key):
                cap, ivory = stock_swatches(parent_page(key))
                low = np.minimum(cap.min(axis=(0, 1)), ivory.min(axis=(0, 1)))
                high = np.maximum(cap.max(axis=(0, 1)), ivory.max(axis=(0, 1)))
                np.testing.assert_array_equal(core, np.clip(core, low, high))

    def test_layout_rejects_one_column_of_gutter_overlap(self):
        # Move left until the two gutters touch, then cross by one column.
        *prior, tile = spec.layout()
        _, _, _, y, w, h = tile
        left = next(a + s for k, t, a, _, s, _ in prior if (k, t) == ('paint', 'shank'))
        x = left + 2 * spec.PAD
        with patch.object(tips, 'TILE', (*SATIN, x, y, w, h)):
            spec.layout()
        with patch.object(tips, 'TILE', (*SATIN, x - 1, y, w, h)), self.assertRaises(ValueError):
            spec.layout()

    def test_one_isolated_tile_with_no_light_and_replicated_gutters(self):
        *prior, tile = spec.layout()
        self.assertEqual(sha256(json.dumps(prior, sort_keys=True).encode()).hexdigest(),
                         spec.source()['controls_uv'])
        self.assertEqual(tuple(tile), tips.TILE)
        self.assertEqual(spec.TILES, (tips.TILE,))
        kind, tag, x, y, w, h = tile
        pad = spec.PAD
        self.assertEqual(((kind, tag), w, h, pad), (SATIN, 126, 126, 9))
        region = np.s_[y-pad:y+h+pad, x-pad:x+w+pad]
        expected = np.zeros((2048, 2048), dtype=bool)
        expected[region] = True
        self.assertEqual(expected.sum(), (w + 2*pad) * (h + 2*pad))
        for k, t, a, b, s, d in prior:
            self.assertFalse(expected[b-pad:b+d+pad, a-pad:a+s+pad].any(), (k, t))

        self.assertEqual(spec.FILES, ('tj_c08_controls', 'tj_c08_rm', 'tj_c08_height'))
        light = parent_page(LIGHT)
        self.assertFalse(light[region].any())
        originals = {key: parent_page(key) for key in spec.FILES}
        pages = {key: page.copy() for key, page in originals.items()}
        reserved, marks = paint_tips.patch(pages, prior)
        np.testing.assert_array_equal(reserved, expected)
        self.assertEqual(pages.keys(), originals.keys())
        for key, core in zip(spec.FILES, satin.artwork(), strict=True):
            with self.subTest(page=key):
                self.assertFalse(originals[key][region].any())
                self.assertTrue(np.array_equal(pages[key][~expected], originals[key][~expected]),
                                'Pixels changed outside the padded tile')
                # Check the four sides and corners independently of np.pad.
                edge = np.arange(-pad, w + pad).clip(0, w - 1)
                np.testing.assert_array_equal(pages[key][region], core[np.ix_(edge, edge)])
                self.assertEqual(marks[tag][key], sha256(core.tobytes()).hexdigest())
                self.assertEqual(sha256(pages[key].tobytes()).hexdigest(), spec.PIXELS[key])
        with self.assertRaises(ValueError):
            paint_tips.patch(pages, prior)


if __name__ == '__main__':
    unittest.main()
