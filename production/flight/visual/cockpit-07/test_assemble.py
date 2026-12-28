"""Failure and non-overwrite checks for the on-demand full aircraft."""
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import assemble as a


class Assembly(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        folder = stack.enter_context(tempfile.TemporaryDirectory(dir=a.HERE))
        self.root = Path(folder) / "Test assembly ü"
        self.root.mkdir()
        self.master = self.root / "Tejas-Mk1.blend"
        self.master.write_bytes(b"isolated master")
        self.output = self.root / "build/Tejas-Mk1-Phase7"
        stack.enter_context(patch.multiple(a, ROOT=self.root, MASTER=self.master,
                                            OUTPUT=self.output, V80=a.checksum(self.master)))
        self.run = stack.enter_context(patch.object(a.subprocess, "run"))

    def tearDown(self):
        self.assertEqual(self.master.read_bytes(), b"isolated master")

    def test_recipe_and_pilot_record(self):
        self.assertEqual(a.recipe(), a.RECIPE)
        self.assertEqual(a.checksum(a.PILOT), a.PILOT_SHA)
        with patch.object(a, "RECIPE", "different"), self.assertRaises(ValueError):
            a.assemble("blender", False)
        self.run.assert_not_called()

    def test_preset_change(self):
        with patch.object(a, "BACKLIGHT_SHA", "different"):
            with self.assertRaisesRegex(ValueError, "6f1636a3"):
                a.assemble("blender", False)
        self.run.assert_not_called()

    def test_existing_output_is_never_replaced(self):
        self.output.mkdir(parents=True)
        file = self.output / a.AIRCRAFT
        file.write_bytes(b"personal copy")
        with self.assertRaises(ValueError):
            a.assemble("blender", False)
        self.run.assert_not_called()
        self.assertEqual(file.read_bytes(), b"personal copy")

    def test_missing_output_in_verify_mode(self):
        with self.assertRaises(ValueError):
            a.assemble("blender", True)
        self.run.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_changed_source(self):
        with patch.object(a, "V80", "different"), self.assertRaises(ValueError):
            a.assemble("blender", False)
        self.run.assert_not_called()

    def test_partial_worker_failure(self):
        self.run.side_effect = subprocess.CalledProcessError(1, ["blender"])
        with self.assertRaises(subprocess.CalledProcessError):
            a.assemble("blender", False)
        self.assertFalse(self.output.exists())
        self.assertEqual(list((self.root / ".research").glob("whole-*")), [])

    def test_copy_guard_and_reopen(self):
        calls = []

        def fake(args, **options):
            self.assertIn("--background", args)
            self.assertIn("--disable-autoexec", args)
            copy = Path(args[args.index("--disable-autoexec") + 1])
            self.assertFalse(copy.samefile(self.master))
            self.assertEqual(a.checksum(copy), a.V80)
            self.assertTrue(options["check"])
            mode, folder = args[-2], Path(args[-1])
            calls.append(mode)
            if mode == "build":
                model = folder / a.AIRCRAFT
                model.write_bytes(b"test output only")
                info = dict(approval=a.APPROVAL, master=a.V80, recipe=a.RECIPE, aircraft=a.checksum(model),
                            bytes=model.stat().st_size, blender="test", installed={"cockpit": a.approved_cockpit()},
                            changedMaterials=104, slotOverrides=113, materialUsers=146,
                            preserved=dict(objects=775, meshes=515, actions=32, packed=108))
                (folder / a.REPORT).write_text(json.dumps(info), encoding="utf-8")

        self.run.side_effect = fake
        first = a.assemble("blender", False)
        self.assertEqual(a.assemble("blender", False), first)
        self.assertEqual(a.assemble("blender", True), first)
        report = self.output / a.REPORT
        original = report.read_bytes()
        corrupt = json.loads(original)
        corrupt["installed"]["cockpit"]["referencePoseMatch"] = False
        report.write_text(json.dumps(corrupt), encoding="utf-8")
        with self.assertRaises(ValueError):
            a.assemble("blender", False)
        report.write_bytes(original)
        (self.output / a.AIRCRAFT).write_bytes(b"edited later")
        with self.assertRaises(ValueError):
            a.assemble("blender", False)
        self.assertEqual(calls, ["build", "verify", "verify"])

    def test_linked_destination(self):
        try:
            (self.root / "build").symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest("No directory symlinks on this host")
        with self.assertRaises(ValueError):
            a.assemble("blender", False)
        self.run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
