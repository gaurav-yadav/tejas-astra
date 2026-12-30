"""Use the two recorded high cameras without requiring a running Blender."""
from copy import deepcopy
import unittest

import arch_gallery as gallery


class HighCamera(unittest.TestCase):
    def test_parked_captures(self):
        pairs = gallery.read(gallery.OUT/'captures.json')['pairs']
        for name, source in gallery.view.poses().items():
            saved = pairs[name+'.day']['settings']
            gallery.high_camera(name, saved)
            self.assertAlmostEqual(saved['pose'][2][3], source['transform'][2][3]-.266, places=6)
            self.assertAlmostEqual(saved['lens'], source['lens_mm'], places=5)

    def test_reject_other_cameras(self):
        pairs = gallery.read(gallery.OUT/'captures.json')['pairs']
        for name, source in gallery.view.poses().items():
            saved = pairs[name+'.day']['settings']
            for label in ('local','translated','rotated','lens','frame','nonfinite','short'):
                with self.subTest(name=name, change=label):
                    settings = deepcopy(saved)
                    if label == 'local':
                        settings['pose'] = source['transform']
                    elif label == 'translated':
                        settings['pose'][2][3] += .0001
                    elif label == 'rotated':
                        settings['pose'][0][1] -= .0001
                    elif label == 'lens':
                        settings['lens'] += .001
                    elif label == 'frame':
                        settings['frame'] = 44
                    elif label == 'nonfinite':
                        settings['pose'][2][3] = float('nan')
                    else:
                        settings['pose'][3].pop()
                    with self.assertRaisesRegex(ValueError, 'R32 camera'):
                        gallery.high_camera(name, settings)
