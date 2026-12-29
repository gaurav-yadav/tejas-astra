"""Offline checks for the C10 lap additions and upholstery texture."""
import unittest

import numpy as np

import upper  # Sets up the shared C09 and C08 artist imports.
import geometry
import lap_hardware
import nap
import palette
import test_geometry as c09


class LapTests(c09.GeometryTests):
    # Reuse C09 closed-solid winding, finite area and UV checks on both tabs.
    @classmethod
    def setUpClass(cls):
        cls.original = geometry.Kit(None)
        lap_hardware.build(cls.original)
        cls.kit = upper.lap()

    def test_kit(self):
        self.assertCountEqual(self.original.parts, upper.LAP)
        self.assertCountEqual(self.kit.parts, upper.LAP)
        for name in upper.LAP:
            base = self.original.parts[name]
            shape = self.kit.parts[name]
            with self.subTest(part=name):
                self.assertGreater(len(shape.vertices), len(base.vertices))
                self.assertGreater(len(shape.faces), len(base.faces))
                self.assertEqual(len(shape.smooth), len(shape.faces))
            for field in ('vertices', 'faces', 'patches', 'smooth', 'uvs', 'solids'):
                with self.subTest(part=name, field=field):
                    original = getattr(base, field)
                    self.assertEqual(getattr(shape, field)[:len(original)], original)

    def test_palette(self):
        tiles = palette.rectangles()
        for name, shape in self.kit.parts.items():
            first = len(self.original.parts[name].faces)
            for index, patch in enumerate(shape.patches[first:], first):
                with self.subTest(part=name, face=index):
                    self.assertIn(patch, tiles)


class NapTests(unittest.TestCase):
    def test_texture_by_tag(self):
        width, height = 83, 47
        left = nap.texture('pad:L', width, height)
        right = nap.texture('pad:R', width, height)
        repeat = nap.texture('pad:L', width, height)
        for channel, a, b, again in zip(
                ('colour', 'height', 'roughness'), left, right, repeat, strict=True):
            with self.subTest(channel=channel):
                for field in (a, b, again):
                    self.assertEqual(field.shape, (height, width))
                    self.assertTrue(np.isfinite(field).all())
                np.testing.assert_array_equal(a, again)
                self.assertFalse(np.array_equal(a, b))
