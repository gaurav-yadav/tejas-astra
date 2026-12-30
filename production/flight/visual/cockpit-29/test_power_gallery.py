"""Check the V92 travel sequence in memory against the fixed V87 cameras."""
from copy import deepcopy
import unittest

import power_gallery as gallery
import power_views as views


class PowerGallery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = gallery.read(gallery.OUT.parent/'cockpit-19/captures.json')['pairs']
        cls.idle = cls.pairs['portIdle.day']['settings']['grip']
        cls.full = cls.pairs['portFull.day']['settings']['grip']

    def test_step_ids(self):
        self.assertEqual(views.CAMERAS, {'eye': 'portIdle.day', 'slot': 'mid.day'})
        self.assertEqual(views.REUSE, {('eye', 0): 'portIdle.day', ('eye', 8): 'portFull.day',
                                     ('slot', 4): 'mid.day'})
        self.assertEqual(views.JOBS, {f'eye{i}.day': ('eye', i) for i in range(1, 8)} |
                                    {f'slot{i}.day': ('slot', i) for i in range(9) if i != 4})

    def test_fixed_cameras_and_travel(self):
        jobs = {pose: job for job, pose in views.JOBS.items()} | views.REUSE
        for (camera, step), job in jobs.items():
            with self.subTest(job=job):
                base = self.pairs[views.CAMERAS[camera]]
                if job in views.JOBS:
                    grip = deepcopy(self.idle)
                    grip[0][3] += .055 * step / 8
                    settings = dict(base['settings'], view=job, grip=grip)
                    data = dict(base, settings=settings, matched=gallery.fingerprint(settings))
                else:
                    data = self.pairs[job]
                args = (step, self.idle, self.full)
                self.assertEqual(gallery.validate(job, data, base, *args), data['settings']['grip'])
                other = self.pairs['mid.day' if camera == 'eye' else 'portIdle.day']
                with self.assertRaises(ValueError):
                    gallery.validate(job, data, other, *args)
                with self.assertRaises(ValueError):
                    gallery.validate(job, data, base, (step + 1) % 9, self.idle, self.full)
                with self.assertRaises(ValueError):
                    gallery.validate(job, dict(data, matched='0'*64), base, *args)

    def test_reject_rehashed_changes(self):
        base = self.pairs['mid.day']
        for field in ('pose', 'lens', 'light', 'input', 'stick', 'view', 'stale', 'short', 'nan'):
            with self.subTest(field=field):
                data = deepcopy(base)
                settings = data['settings']
                if field == 'pose':
                    settings['pose'][0][3] += .001
                elif field == 'lens':
                    settings['lens'] += .01
                elif field == 'light':
                    settings['lights'][0][3] += .01
                elif field == 'input':
                    data['input'][0] += .1
                elif field == 'stick':
                    data['moving']['SM_TJ_In_CentreGrip'][1][3] += .001
                elif field == 'view':
                    settings['view'] = 'slot3.day'
                elif field == 'stale':
                    settings['grip'] = self.full
                elif field == 'short':
                    settings['grip'].pop()
                elif field == 'nan':
                    settings['grip'][1][3] = float('nan')
                data['matched'] = gallery.fingerprint(settings)
                with self.assertRaises(ValueError):
                    gallery.validate('mid.day', data, base, 4, self.idle, self.full)

    def test_missing_grip(self):
        base = self.pairs['portIdle.day']
        data = deepcopy(self.pairs['portFull.day'])
        del data['settings']['grip']
        data['matched'] = gallery.fingerprint(data['settings'])
        with self.assertRaisesRegex(ValueError, 'transform'):
            gallery.validate('portFull.day', data, base, 8, self.idle, self.full)


if __name__ == '__main__':
    unittest.main()
