"""Exercise the archive and deliberately break measured image traces in memory."""
from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion_pixels import ARCHIVE, REVIEW, check, compare_patches, measure, patch_result, trace


class MotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = measure(REVIEW)
        cls.state = trace()

    def reject(self, expected, **change):
        with self.assertRaisesRegex(ValueError,expected):
            check({**self.data, **change}, self.state)

    def test_review(self):
        result = check(self.data,self.state)
        self.assertEqual(len(result),11)
        self.assertEqual(result['patches']['canopy']['pairs'],96)
        self.assertTrue(0 < result['patches']['trailing']['pairs'] < 96)

    def test_original_has_local_canopy_change(self):
        with self.assertRaisesRegex(ValueError,'canopy patch changed'):
            check(measure(ARCHIVE/'motion.mp4'),self.state)

    def test_small_return_fault(self):
        for key in ('trailing','canopy','main','bay'):
            tile = self.data[key].copy()
            # Guarantee high contrast even when the source happens to be grey.
            tile[192,-4:,-4:] = np.where(tile[0,-4:,-4:] < 128, 255, 0)
            result = compare_patches({**self.data, key:tile},self.state)[key]
            self.assertEqual(result['frames'],[0,192])
            self.assertEqual(result['topLeft'],[624,344])
            self.assertEqual(result['flaggedPairs'],1)
            self.reject(key+' patch changed', **{key:tile})

    def test_exact_threshold(self):
        tile = np.zeros((193,4,4,3), dtype=np.uint8)
        tile[192,:,:,0] = 95
        tile[192,-1,-1,0] = 111
        # 15 * 95 + 111 = 1,536 across 48 channels, exactly 32.
        report = patch_result(tile,np.array([0]))
        self.assertEqual((report['peak'],report['flaggedPairs']),(32,1))
        tile[192,-1,-1,0] = 110
        self.assertEqual(patch_result(tile,np.array([0]))['flaggedPairs'],0)

    def test_sill_and_bay_faults_reported_together(self):
        canopy = self.data['canopy'].copy()
        canopy[0] = 0
        bay = self.data['bay'].copy()
        bay[192,-4:,-4:] = np.where(bay[0,-4:,-4:] < 128, 255, 0)
        self.reject(r'(?s)canopy sill dark.*canopy patch changed.*bay patch changed',
                    canopy=canopy, bay=bay)

    def test_unmatched_airbrake_travel(self):
        rear = self.data['trailing'].copy()
        brake = self.state['airbrakeTravel']
        index = int(np.flatnonzero(~np.isclose(brake,brake[::-1]))[0])
        rear[index,-4:,-4:] = 255
        self.assertEqual(check({**self.data, 'trailing':rear},self.state)['patches']['trailing'],
                         compare_patches(self.data,self.state)['trailing'])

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
