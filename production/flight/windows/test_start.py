"""Offline checks on a disposable copy of the Lua inputs and run record."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import start


class WindowsStart(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name) / "Pilot test ü"
        self.lua = self.base / "module/Tejas-Mk1"
        shutil.copytree(start.FLIGHT / "module/Tejas-Mk1", self.lua)
        self.manifest = self.base / "review.json"
        shutil.copyfile(start.MANIFEST, self.manifest)

    def inspect_files(self):
        return start.check_module(self.lua.parent, self.manifest)

    def test_source_manifest(self):
        package = self.inspect_files()
        self.assertEqual(len(package["files"]), 9)
        self.assertEqual(package["references"], 8)
        self.manifest.write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "manifest"):
            self.inspect_files()

    def test_changed_missing_or_added(self):
        entry = self.lua / "entry.lua"
        entry.write_bytes(b"-- different\n")
        with self.assertRaisesRegex(ValueError, "entry.lua"):
            self.inspect_files()
        entry.unlink()
        with self.assertRaisesRegex(ValueError, "entry.lua"):
            self.inspect_files()
        (self.lua / "extra.lua").write_bytes(b"return true")
        with self.assertRaisesRegex(ValueError, "Extra"):
            self.inspect_files()

    def test_spelling(self):
        (self.lua / "Input").rename(self.lua / "swap")
        (self.lua / "swap").rename(self.lua / "input")
        with self.assertRaisesRegex(ValueError, "differently named"):
            self.inspect_files()

    def test_without_git_metadata(self):
        # A complete copy inside an unrelated checkout must not inherit its revision.
        with patch.object(start, "ROOT", self.base), patch.object(subprocess, "run") as run:
            self.assertEqual(start.revision(), (None, None))
            run.assert_not_called()

    def test_without_git_executable(self):
        (self.base / ".git").mkdir()
        with patch.object(start, "ROOT", self.base), patch.object(subprocess, "run", side_effect=FileNotFoundError):
            commit, dirty = start.revision()
        self.assertEqual((commit, dirty), (None, None))
        with patch.object(start, "revision", return_value=(commit, dirty)):
            report = start.inspect()
            text = start.worksheet(report)
            self.assertIn("Revision `unconfirmed`", text)
            self.assertIn("Local changes at creation — unconfirmed", text)
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(start.main([]), 0)
            self.assertIn("Git revision and local changes unconfirmed", out.getvalue())

    def test_no_clobber(self):
        report = start.inspect()
        first = self.base / start.begin(report, self.base)
        results = first / "RESULTS.md"
        self.assertEqual(json.loads((first / "SOURCE.json").read_text(encoding="utf-8")), report)
        text = results.read_text(encoding="utf-8")
        for row in ("Stock player", "Stock keyboard", "Stock controller", "Stock indication", "Stock views",
                    "Stock reload", "Active Saved Games profile",
                    "Combined integration", "Asymmetric sample", "Optional v0.2", "Runway"):
            self.assertIn("| " + row, text)
        sections = text.split("## ")[1:]
        self.assertEqual([section.splitlines()[0] for section in sections],
                         ["Test session", "Stock control", "Host and input evidence", "First-flight evidence"])
        for i, section in enumerate(sections):
            rows = [line.strip("|").split("|") for line in section.splitlines() if line.startswith("| ")][2:]
            self.assertEqual(len(rows), [13, 6, 7, 14][i])
            for row in rows:
                cells = [cell.strip() for cell in row]
                self.assertEqual(len(cells), 2 if i == 0 else 4)
                self.assertEqual(cells[-1], "—")
                self.assertTrue(all(cells))
                if i:
                    self.assertEqual(cells[0].startswith("Stock "), i == 1)
                    self.assertTrue(cells[2] == "UNVERIFIED" or cells[2].startswith("BLOCKED pending "))
        self.assertIn("Process restart", text)
        self.assertIn("windows/MOTION.md", text)
        # Resolve from a generated run, not the testbench template's folder.
        run = start.ROOT / "build/windows/run-test"
        for ref in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
            if ref == "SOURCE.json":
                continue
            target = (run / ref).resolve()
            self.assertTrue(target.is_relative_to(start.ROOT) and target.is_file(), ref)
        self.assertNotIn("| PASS |", text)
        self.assertNotIn(str(start.ROOT), text)
        self.assertNotIn(str(start.ROOT), json.dumps(report))
        results.write_bytes(b"real run")
        second = self.base / start.begin(report, self.base)
        self.assertNotEqual(first, second)
        self.assertEqual(results.read_bytes(), b"real run")

    def test_linked_build(self):
        try:
            (self.base / "build").symlink_to(self.lua, target_is_directory=True)
        except OSError:
            self.skipTest("No directory symlinks on this host")
        with self.assertRaisesRegex(ValueError, "local build"):
            start.begin(start.inspect(), self.base)
        self.assertFalse((self.lua / "windows").exists())

    def test_default_is_read_only(self):
        with patch.object(start, "begin") as begin, redirect_stdout(StringIO()):
            self.assertEqual(start.main([]), 0)
            begin.assert_not_called()
        with patch.object(start, "inspect", side_effect=ValueError("changed")), \
                patch.object(start, "begin") as begin, redirect_stderr(StringIO()):
            self.assertEqual(start.main(["--new"]), 2)
            begin.assert_not_called()


class InstalledBlender(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "V80 copy ü"
        self.root.mkdir()
        script = self.root / "Blender test.exe"
        script.touch()
        self.executable = script
        self.master = self.root / "Tejas-Mk1.blend"
        self.master.write_bytes(b"unchanged")
        self.inventory = json.loads(start.INVENTORY.read_bytes())
        for key in ("actionNamesMatched", "edmArgumentsVerified", "viewer", "dcs", "runtimeLODs"):
            del self.inventory[key]
        self.valid = b"TEJAS_INVENTORY " + json.dumps(self.inventory).encode() + b"\r\n"

    def run_copy(self, invoke):
        def digest(path):
            return hashlib.sha256(path.read_bytes()).hexdigest()

        with patch.object(start, "ROOT", self.root), patch.object(start.subprocess, "run", side_effect=invoke):
            return start.check_blender(self.executable, digest(self.master), digest)

    def test_batch_inspection(self):
        def invoke(argv, **opts):
            self.assertEqual(argv[:4], [str(self.executable), "--background", "--factory-startup",
                                        "--disable-autoexec"])
            self.assertEqual(argv[5:], ["--python-exit-code", "1", "--python",
                                        str(start.FLIGHT / "studio/inspect-copy.py")])
            self.assertEqual(opts["timeout"], 120)
            self.assertNotIn("shell", opts)
            copy = Path(argv[4])
            self.assertFalse(copy.samefile(self.master))
            self.assertEqual(copy.read_bytes(), self.master.read_bytes())
            self.assertEqual(copy.name, "V80-live.blend")
            self.assertEqual(copy.parent.parent, self.root / ".research/phase5")
            for key in ("TMPDIR", "TEMP", "TMP"):
                self.assertEqual(opts["env"][key], str(copy.parent))
            return subprocess.CompletedProcess(argv, 0, b"UI \xfc\r\n" + self.valid + b"Blender quit\r\n")

        result = self.run_copy(invoke)
        self.assertEqual(result["surfaces"], 703)
        self.assertEqual(result["triangles"], 1069023)
        self.assertEqual(result["frame"], 1)
        self.assertNotIn(str(self.root), json.dumps(result))
        self.assertEqual(list((self.root / ".research/phase5").iterdir()), [])

    def test_report_shape(self):
        for data in (b"", self.valid * 2, b"TEJAS_INVENTORY [1]", b"TEJAS_INVENTORY {}"):
            with self.subTest(data=data[:18]), self.assertRaises(ValueError):
                start.inventory_result(data)
        self.inventory["blender"] = "other version"
        doc = b"TEJAS_INVENTORY " + json.dumps(self.inventory).encode()
        self.assertEqual(start.inventory_result(doc)["version"], "other version")
        for name, value in (("frame", True), ("actions", self.inventory["actions"][1:] + ["wrong"]),
                            ("packed_images", 107), ("linked_libraries", 1), ("extra", 0)):
            observed = {**self.inventory, name: value}
            with self.subTest(field=name), self.assertRaisesRegex(ValueError, name):
                start.inventory_result(b"TEJAS_INVENTORY " + json.dumps(observed).encode())

    def test_missing_executable_or_bad_reference(self):
        self.executable.unlink()
        with self.assertRaisesRegex(ValueError, "full path"):
            self.run_copy(None)
        with patch.object(start, "INVENTORY", self.master), self.assertRaisesRegex(ValueError, "reference|Reference"):
            start.inventory_result(self.valid)

    def test_failed_or_changed_copy(self):
        with self.assertRaisesRegex(ValueError, "120 seconds"):
            self.run_copy(subprocess.TimeoutExpired("Blender", 120))
        with self.assertRaisesRegex(ValueError, "code 7.*assertion failed") as caught:
            error = str(self.root).encode() + b"\nassertion failed"
            self.run_copy(lambda *a, **kw: subprocess.CompletedProcess(a, 7, self.valid, error))
        self.assertNotIn(str(self.root.parent), str(caught.exception))
        self.assertLess(len(str(caught.exception)), 680)

        def mutate(argv, **opts):
            Path(argv[4]).write_bytes(b"changed")
            return subprocess.CompletedProcess(argv, 0, self.valid)

        with self.assertRaisesRegex(ValueError, "bytes changed"):
            self.run_copy(mutate)
        self.assertEqual(self.master.read_bytes(), b"unchanged")
        self.assertEqual(list((self.root / ".research/phase5").iterdir()), [])

    def test_scratch_cannot_escape(self):
        target = self.root / "outside"
        target.mkdir()
        try:
            (self.root / ".research").symlink_to(target, target_is_directory=True)
        except OSError:
            self.skipTest("No directory symlinks on this host")
        with self.assertRaisesRegex(ValueError, "local"):
            self.run_copy(None)
        self.assertEqual(list(target.iterdir()), [])

    def test_failed_inventory_does_not_start_session(self):
        with patch.object(start, "check_blender", side_effect=ValueError("mismatch")), \
                patch.object(start, "begin") as begin, redirect_stderr(StringIO()):
            self.assertEqual(start.main(["--blender", str(self.executable), "--new"]), 2)
            begin.assert_not_called()


if __name__ == "__main__":
    unittest.main()
