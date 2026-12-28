"""Focused in-memory failures plus a read-only smoke test against this checkout."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import preflight as p


class Handoff(unittest.TestCase):
    def test_checkout_and_no_evidence(self):
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(p.main(["--json"]), 0)
        report = json.loads(output.getvalue())
        self.assertEqual(report["v80"]["sha256"], p.SOURCE)
        self.assertEqual(set(report["evidence"]), set(p.VIEWS) | {"runtime_log"})
        self.assertIn("UNVERIFIED", report["runtime"])

    def test_partial_is_never_complete(self):
        log = str(p.ROOT / "production/flight/WINDOWS.md")
        with redirect_stdout(StringIO()):
            self.assertEqual(p.main(["--require-evidence", "--runtime-log", log]), 1)

    def test_reject_invalid_input(self):
        with redirect_stderr(StringIO()):
            self.assertEqual(p.main(["--viewer", str(p.ROOT / "production/flight/WINDOWS.md")]), 2)
            self.assertEqual(p.main(["--lod", str(p.ROOT / "production")]), 2)

    def test_reject_renamed_capture(self):
        with patch.object(p, "digest", return_value="same"), patch.object(p, "regular", side_effect=lambda x: x):
            from io import BytesIO
            with patch.object(Path, "open", side_effect=lambda *_: BytesIO(b"\xff\xd8\xff")):
                with self.assertRaisesRegex(ValueError, "Identical capture bytes"):
                    p.evidence({"viewer": Path("first.jpg"), "lod": Path("second.jpg")})

    def test_revision_mismatch(self):
        log = {"saved": p.SOURCE, "objects": 3, "packed": 1, "preserved": {"actions": 1}}
        inventory = {"source": p.SOURCE, "objects_in_file": 3, "packed_images": 1,
                     "actionNamesMatched": 1, "actions": ["action"]}
        with self.assertRaisesRegex(ValueError, "recorded V80"):
            p.identity("invalid", log, inventory)
        with self.assertRaisesRegex(ValueError, "count disagrees"):
            p.identity(p.SOURCE, log, dict(inventory, packed_images=0))


if __name__ == "__main__":
    unittest.main()
