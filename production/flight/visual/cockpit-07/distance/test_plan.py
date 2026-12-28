"""Math checks only. No Blender import."""
import math
import unittest
import plan


class Framing(unittest.TestCase):
    def inside(self, cam, points, margin):
        x0, y0, x1, y1 = plan.bounds(cam, points)
        self.assertGreaterEqual(min(x0, y0, 1-x1, 1-y1), margin)

    def test_field(self):
        for cam in plan.VIEWS.values():
            self.assertAlmostEqual(cam['hfov_deg'], 28.07248693585)
            self.assertAlmostEqual(math.dist(cam['focus'], cam['eye'])*36/cam['lens'], cam['span'])
            for component in plan.project(cam, cam['focus']):
                self.assertAlmostEqual(component, .5)
        # Forward +X makes -Y screen right and +Z screen up.
        fixture = dict(eye=(0, 0, 0), focus=(1, 0, 0), lens=36)
        self.assertEqual(plan.project(fixture, (1, -.5, .28125)), (1., 0.))

    def test_coverage(self):
        self.inside(plan.VIEWS['canopy'], plan.CABIN_POINTS, .1)
        self.inside(plan.VIEWS['nose'], plan.NOSE + plan.CANOPY, .05)
        for key in ('full', 'opposite'):
            self.inside(plan.VIEWS[key], plan.AIRFRAME + plan.LANDMARKS, .07)

    def test_distance_and_mirror(self):
        cams = list(plan.VIEWS.values())
        for cam in cams[:3]:
            d = plan.unit(plan.minus(cam['focus'], cam['eye']))
            self.assertGreater(d[0], 0)
            self.assertLess(d[2], 0)
            self.assertAlmostEqual(plan.dot(d, plan.unit((1.04, -1, -.82))), 1)
        for left, right in [('full','opposite'), ('canopy','canopyR'), ('nose','noseR')]:
            for x, y, z in (plan.LANDMARKS if left=='full' else plan.CABIN_POINTS):
                u, v = plan.project(plan.VIEWS[left], (x, y, z))
                a, b = plan.project(plan.VIEWS[right], (x, -y, z))
                self.assertAlmostEqual(u+a, 1.)
                self.assertAlmostEqual(v, b)

    def test_pixel_regions(self):
        for cam in plan.VIEWS.values():
            for w, h in ((1280, 720), (1944, 1094)):
                l, t, r, b = plan.region(cam, w, h)
                self.assertTrue(0 <= l < r <= w and 0 <= t < b <= h)
                self.assertLess((r-l)*(b-t), w*h)
                for p in plan.CABIN_POINTS:
                    x, y = plan.project(cam, p, w/h)
                    self.assertTrue(l <= x*w < r and t <= y*h < b)


if __name__ == '__main__':
    unittest.main()
