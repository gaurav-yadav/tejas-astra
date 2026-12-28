"""Offline checks on a disposable copy of the Lua inputs and run record."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import re
from pathlib import Path
import shutil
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


if __name__ == "__main__":
    unittest.main()
