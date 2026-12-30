"""Exercise the read-only package comparison using a disposable profile."""
from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

if __package__:
    from . import verify_r3 as check
else:
    import verify_r3 as check


class PackageCheck(unittest.TestCase):
    def call(self, profile=None, code=0):
        result = io.StringIO()
        args = [] if profile is None else ["--profile", str(profile)]
        with redirect_stdout(result), redirect_stderr(result):
            actual = check.main(args)
        output = result.getvalue()
        self.assertEqual(actual, code, output)
        if profile:
            self.assertNotIn(str(profile), output)
        return output

    def test_source_only(self):
        self.assertIn("Source only", self.call())
        self.assertIn("active Saved Games", self.call(check.SOURCE, 2))

    def test_unusable_path_or_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.call(Path(tmp) / "absent", 2)
            with patch.object(check, "SOURCE", Path(tmp)):
                self.assertIn("source mismatch", self.call(code=2))

    def test_disposable_copy_and_local_differences(self):
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp) / "DCS local ü"
            for folder in check.FOLDERS:
                shutil.copytree(check.SOURCE / folder, profile / folder)
            (profile / "unrelated.txt").write_text("private")
            self.assertIn("87/87 identical", self.call(profile))
            module = profile / check.FOLDERS[0]
            mission = profile / check.FOLDERS[1] / "TejasV80-approach.miz"
            mission.unlink()
            changed = module / "TejasV80.lua"
            changed.write_text("-- modified")
            extra = module / "Cockpit/Scripts/qa_axes.lua"
            extra.write_text("-- extra")
            (module / "PRIVATE_EXTRA").mkdir()
            real_open = Path.open

            def guarded(path, *args, **kwargs):
                if path == extra or path.name == "unrelated.txt":
                    self.fail("Unexpected entry opened")
                return real_open(path, *args, **kwargs)

            with patch.object(Path, "open", guarded):
                text = self.call(profile, 1)
            self.assertIn("85/87 identical | 1 missing | 1 changed | 2 extra", text)
            self.assertIn("Changed Mods/aircraft/TejasV80/TejasV80.lua", text)
            self.assertIn("Missing Missions/TejasV80/TejasV80-approach.miz", text)
            self.assertNotIn("PRIVATE_EXTRA", text)
            self.assertFalse(mission.exists())
            self.assertEqual(changed.read_text(), "-- modified")
            self.assertEqual(extra.read_text(), "-- extra")

    def test_reject_redirected_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp)
            try:
                (profile / "Mods").symlink_to(check.SOURCE / "Mods", target_is_directory=True)
            except (NotImplementedError, OSError):
                self.skipTest("Directory links unavailable")
            self.assertIn("redirected", self.call(profile, 2))


if __name__ == "__main__":
    unittest.main()
