"""Material worksheet unit tests. Blender is unnecessary."""
import csv
import io
import unittest

import map_report as report
import maps
try:
    import numpy as np
except ImportError:
    np = None


@unittest.skipUnless(np is not None, "UV measurements need NumPy, bundled with Blender on the Mac")
class Coverage(unittest.TestCase):
    def test_orientation_flat_and_outside(self):
        data = np.array([
            ((0, 0), (1, 0), (0, 1)),
            ((0, 0), (0, 1), (1, 0)),
            ((-1, -1), (-1, -1), (-1, -1)),
            ((0, .5), (.5, .5), (1, .5)),
            ((0, .5), (.5, .5), (1.1, .75)),
        ])
        self.assertEqual(maps.measure(data), dict(triangles=5, lowArea=2, outsideUnit=2,
                                                  lower=[-1, -1], upper=[1.1, 1]))

    def test_parked_bevel(self):
        # The evaluated outer edge differs by one float32 step across evaluations.
        x = np.float32(.006)
        y = np.float32(.005)
        step = np.spacing(x)
        tris = np.array([[(x, y), (x+step, y+step), (x, y)],
                         [(x, y), (x+step, y+step), (x-step, y)],
                         [(x, y), (x+1.e-5, y), (x, y+1.e-5)]])
        self.assertEqual(maps.measure(tris)["lowArea"], 2)

    def test_no_fabricated_measurements(self):
        for uv in (np.array([]), np.empty((0, 3, 2)), np.ones((1, 3, 3)),
                   np.full((1, 3, 2), np.nan), np.full((1, 3, 2), np.inf)):
            with self.assertRaises(ValueError):
                maps.measure(uv)


class Sources(unittest.TestCase):
    def test_unique_sampler_layers(self):
        mat = {"image_nodes": [
            {"named_uv": ["Trim"], "active_uv": False},
            {"named_uv": ["Light"], "active_uv": True},
            {"named_uv": ["Trim"], "active_uv": False}]}
        self.assertEqual(maps.samples(mat, "Base"), ["Base", "Light", "Trim"])
        self.assertEqual(maps.samples(mat, "Light"), ["Light", "Trim"])

    def test_actual_visible_options(self):
        record = {"case": "clean", "frame": 1, "groups": {"exterior": []}}
        names = record["groups"]["exterior"]
        names.extend({"name": "SM_TJ_V1_ChuteClosed_" + side} for side in "LR")
        maps.check_state(record)
        record["case"] = "pair"
        with self.assertRaises(ValueError):
            maps.check_state(record)
        names.extend({"name": "SM_TJ_Tank" + kind + "_" + side}
                     for kind in ("Graphic", "Shell", "Blend") for side in "LR")
        maps.check_state(record)
        record["case"] = "clean"
        with self.assertRaises(ValueError):
            maps.check_state(record)
        record.update(case="spread", frame=601)
        names[:] = [{"name": "SM_TJ_V1_ChuteOpen_" + side} for side in "LR"]
        with self.assertRaises(ValueError):
            maps.check_state(record)
        names.extend({"name": "SM_TJ_V1_Fabric" + kind} for kind in ("Fan", "Trail", "Canopy"))
        maps.check_state(record)
        record["frame"] = 1
        with self.assertRaises(ValueError):
            maps.check_state(record)

    def test_bounds_only_tolerate_small_rounding(self):
        item = dict(bounds=[.8080624938], n=6, UV="Wings")
        self.assertTrue(report.same_surface(item, dict(item, bounds=[.8080624342])))
        self.assertFalse(report.same_surface(item, dict(item, bounds=[.8085])))
        self.assertFalse(report.same_surface(item, dict(item, n=7)))
        self.assertFalse(report.same_surface(item, dict(item, UV="wings")))

    def test_assignment_swaps_do_not_hide_behind_equal_counts(self):
        seen = {}
        def register(names, users):
            textures = [{"node": key, "named_uv": [layer]} for key, layer in zip(("A", "B"), names)]
            source = {"Paint": {"image_nodes": textures, "users": users}}
            report.remember({}, source, "spread", {}, seen)
        register(["No-step", "Wear"], ["L"])
        register(["No-step", "Wear"], ["L", "R"])
        with self.assertRaisesRegex(ValueError, "Sampler"):
            register(["Wear", "No-step"], ["L", "R"])

    def test_shift_between_versions(self):
        def mapped(edge):
            layer = {"lower": [edge, 0.0], "upper": [1.0, 0.8], "triangles": 5}
            slot = {"slot": 0, "faces": 3, "uvTriangles": {"Trim": layer}}
            return {"Fin": {"type": "MESH", "uv": ["Trim"], "render_uv": "Trim", "bindings": [slot]}}
        report.same_mappings(mapped(.002), mapped(.00200001))
        with self.assertRaisesRegex(ValueError, "changed on Fin"):
            report.same_mappings(mapped(.002), mapped(.2))

    def test_fin_negative_and_positive(self):
        import json
        data = json.loads((report.DEST/"fin.json").read_text(encoding="utf-8"))
        digest = report.sha((report.HERE/"fin_check.py").read_bytes())
        expected = report.assemble.V80
        report.check_fin(data, expected, digest)
        item = data["views"]["starboard"]["Normal"]
        item["zero"]["maxAbs"] = .05
        with self.assertRaisesRegex(ValueError, "starboard Normal"):
            report.check_fin(data, expected, digest)
        item["zero"]["maxAbs"] = 0
        item["one"]["overOneMillionth"] = 0
        with self.assertRaisesRegex(ValueError, "starboard Normal"):
            report.check_fin(data, expected, digest)

    def test_path_classes_only(self):
        for value in ("/foreign/art", r"C:\external\image", r"\\server\share\folder"):
            self.assertEqual(maps.path_class(value), "Absolute")
        self.assertEqual(maps.path_class("//art/image.png"), "Blender relative")
        self.assertEqual(maps.path_class(" "), "Blank")
        self.assertEqual(maps.path_class("private.png"), "Relative")

    def test_portable_csv(self):
        data = report.csv_file(["A", "B"], [("L", "edge, inset"), ("R", "Tint • panel")])
        self.assertEqual(list(csv.reader(io.StringIO(data.decode()))),
                         [["A", "B"], ["L", "edge, inset"], ["R", "Tint • panel"]])
        for unsafe in ("=formula", "@name", "+name", "-name", "\tname"):
            with self.assertRaises(ValueError):
                report.csv_file(["Material"], [(unsafe,)])


if __name__ == "__main__":
    unittest.main()
