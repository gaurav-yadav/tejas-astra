"""Exercise the archive and deliberately break measured image traces in memory."""
from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion_pixels import ARCHIVE, check, measure, trace


class MotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = measure(ARCHIVE/'motion.mp4')
        cls.state = trace()

    def reject(self, expected, **change):
        with self.assertRaisesRegex(ValueError,expected):
            check({**self.data, **change}, self.state)

    def test_archive(self):
        self.assertEqual(len(check(self.data,self.state)),10)

    def test_one_frozen_strip(self):
        self.reject('outerL insufficient', outerL=np.full(193,self.data['outerL'][0]))

    def test_wrong_side(self):
        self.reject('innerR direction', innerR=self.data['innerL'])

    def test_fin_reversed(self):
        self.reject('fin direction', fin=40-self.data['fin'])

    def test_single_surface_pop(self):
        strip = self.data['innerL'].copy()
        strip[7] = strip[-8] = strip[36]
        self.reject('innerL sudden step', innerL=strip)

    def test_wrong_closing_schedule(self):
        plate = self.data['brakeR'].copy()
        plate[97:] = plate[95::-1]
        self.reject('brakeR unequal', brakeR=plate)

    def test_frozen_midpoint_on_both_legs(self):
        tile = self.data['canopy'].copy()
        tile[40:45] = tile[40]
        tile[148:153] = tile[40]
        self.reject('canopy stalled', canopy=tile)

    def test_dark_sill_on_both_legs(self):
        tile = self.data['canopy'].copy()
        # Same fault at equal canopy positions, outside all five reference poses.
        for x, y in ((79, 73), (85, 70), (91, 67), (96, 64), (102, 60)):
            tile[[53, 139], y, x, :] = 0
        self.reject(r'canopy sill dark at 53 .*2 frames', canopy=tile)

    def test_local_shadow(self):
        tile = self.data['canopy'].copy()
        tile[53, 67, 91, :] = 0
        check({**self.data, 'canopy': tile}, self.state)

    def test_wrong_camera(self):
        self.reject('bay (wrong image|stalled)', bay=self.data['main'])

    def test_lost_return(self):
        tile = self.data['main'].copy()
        tile[144] = tile[170]
        self.reject('main unmatched return', main=tile)

    def test_wrong_midpoint(self):
        tile = self.data['bay'].copy()
        tile[48] = tile[144] = tile[24]
        self.reject('bay wrong image at 50%', bay=tile)


if __name__ == '__main__':
    unittest.main()
