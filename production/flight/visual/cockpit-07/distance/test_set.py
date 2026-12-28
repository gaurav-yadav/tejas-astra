"""Negative controls for the distance evidence. No scene or image writes."""
from copy import deepcopy
import json
import unittest

import numpy as np
import compare_set as audit


class Triplet(unittest.TestCase):
    def setUp(self):
        self.original = audit.read(audit.LEDGER)
        self.scripts = {"render.py": "7"*64}
        self.job = "canopy.closed"
        self.run = deepcopy(self.original)
        self.run["otherObjects"] += 2
        camera = audit.VIEWS["canopy"]
        base = dict(job=self.job, frame=1, source=self.original["source"], scripts=self.scripts,
                    device="CPU", blender=self.original["blender"], engine="CYCLES",
                    camera=json.loads(json.dumps(camera)), size=audit.SAMPLE[0], samples=audit.SAMPLE[1],
                    region=list(audit.region(camera, *audit.SAMPLE[0])), detailBounds=[670, 410, 990, 640],
                    look="controls", recipe="2"*64, elapsed=1.2)
        self.rows = {key: deepcopy(dict(base, seed=seed, revision=key, sha256=str(i)*64))
                     for i, (key, seed) in enumerate(audit.SEEDS.items())}

    def validate(self, rows=None, run=None):
        audit.check(self.job, rows or self.rows, run or self.run, self.original, self.scripts)

    def test_matching(self):
        self.validate()
        with self.assertRaises(ValueError):
            self.validate({"Full": self.rows["Full"]})

    def test_controls(self):
        for field, value in [("seed", 45), ("revision", "Full"), ("size", [1920, 1079]),
                             ("frame", 73), ("recipe", "3"*64), ("elapsed", float("inf")),
                             ("source", "7"*64), ("look", "V80"), ("scripts", {})]:
            rows = deepcopy(self.rows)
            rows["Repeat"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.validate(rows=rows)

    def test_shared_errors(self):
        for field, value in [("look", "V80"), ("samples", 3), ("detailBounds", [-1, 10, 20, 30]),
                             ("device", "METAL"), ("frame", 73), ("sha256", "invalid")]:
            rows = deepcopy(self.rows)
            for item in rows.values():
                item[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.validate(rows=rows)
        rows = deepcopy(self.rows)
        for item in rows.values():
            item["camera"]["lens"] = 52
        with self.assertRaisesRegex(ValueError, "Camera"):
            self.validate(rows=rows)

    def test_trial_evidence(self):
        for key, value in [("otherObjects", 759), ("hidden", {}), ("restored", False),
                           ("after", {}), ("removedTriangles", 0), ("animationSHA256", "9"*64)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.validate(run=dict(self.run, **{key: value}))

    def test_pose_pairs_and_repeat_noise(self):
        evidence = {key: {"rows": deepcopy(self.rows), "audit": dict(self.run)} for key in audit.JOBS}
        audit.same_trials(evidence)
        evidence["full.open"]["rows"]["Full"]["detailBounds"][0] += 1
        with self.assertRaisesRegex(ValueError, "Panel moved"):
            audit.same_trials(evidence)
        images = [np.zeros((18, 32, 3), np.uint8) for _ in range(3)]
        with self.assertRaisesRegex(ValueError, "noise"):
            audit.pixels(images, dict(size=[32, 18], region=(1, 2, 20, 12)))


if __name__ == "__main__":
    unittest.main()
