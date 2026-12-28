"""Verify that a mixed camera, pose, asset or copy cannot enter the comparison."""
from copy import deepcopy
from hashlib import sha256
import json
import unittest

import numpy as np

import aircraft_gallery as gallery


class Comparison(unittest.TestCase):
    def setUp(self):
        self.build = dict(aircraft="2"*64, blender="5.1.1")
        state = dict(view="parked", frame=1, pose=[1, [], [], 14, False], paired=False,
                     size=[1920, 1080], renderer="CYCLES", samples=64, seed=45, device="CPU",
                     blender="5.1.1", lens=70, lights=[0]*12, floor=[False, []],
                     sourceScript=gallery.assemble.checksum(gallery.SCRIPT))
        digest = sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()
        v80 = gallery.assemble.V80
        self.shots = {k: dict(source=v80, model=self.build["aircraft"] if k == "saved" else v80,
                               revision=k, settings=deepcopy(state), recipe=digest, sha256="a"*64, elapsed=4)
                      for k in gallery.VERSIONS}

    def test_copy_and_recipe(self):
        gallery.check("parked", self.shots, self.build)
        for key, value in [("revision", "source"), ("recipe", "7"*64), ("model", gallery.assemble.V80),
                           ("elapsed", 0), ("source", "0"*64)]:
            rows = deepcopy(self.shots)
            rows["saved"][key] = value
            with self.subTest(field=key), self.assertRaises(ValueError):
                gallery.check("parked", rows, self.build)

    def test_pose_and_light(self):
        with self.assertRaises(ValueError):
            gallery.check("doors", self.shots, self.build)
        self.shots["controls"]["settings"]["lights"][0] = 1
        with self.assertRaises(ValueError):
            gallery.check("parked", self.shots, self.build)

    def test_rgb(self):
        frames = {name: np.zeros((10, 10, 3), np.uint8) for name in gallery.VERSIONS}
        frames["controls"][0, 1, 1] = 255
        frames["source"][2, 3] = (20, 40, 0)
        counts = gallery.metrics(frames)
        self.assertEqual(counts["source"]["maxChange"], 40)
        self.assertEqual(counts["source"]["differentPixels"], 1)
        self.assertEqual(counts["controls"]["maxChange"], 255)


if __name__ == "__main__":
    unittest.main()
