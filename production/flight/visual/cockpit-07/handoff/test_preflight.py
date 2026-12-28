"""Focused in-memory failures plus a read-only smoke test against this checkout."""
from contextlib import redirect_stdout, redirect_stderr
from io import BytesIO, StringIO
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

    def test_reject_incomplete_or_filled_in_template_before_creating_a_run(self):
        original = p.read
        path = p.ROOT / "production/flight/testbench/WINDOWS-CHECKS.md"
        text = original(path)
        profile = next(row for row in text.splitlines() if row.startswith("| Active Saved Games"))
        candidate = next(row for row in text.splitlines() if row.startswith("| Candidate source"))
        keyboard = next(row for row in text.splitlines() if row.startswith("| Stock keyboard"))
        self.assertEqual(p.blank_session(text), p.blank_session(text.replace("\n", "\r\n")))
        for damaged in ("nonblank but no test card", text.replace("## Test session", "## Wrong"),
                        text + "\n## Stock control", text.replace("Stock controller", "Stock keyboard"),
                        text.replace("| UNVERIFIED |", "| PASS |", 1), text.replace(profile, ""),
                        text[:text.index("## First-flight evidence") + len("## First-flight evidence")],
                        text.replace(candidate, "").replace(keyboard, keyboard + "\n" + candidate),
                        text.replace(candidate, candidate.replace("—", "PASS · HOST-01")),
                        text.replace(keyboard, "| Stock keyboard | UNVERIFIED | — |")):
            with self.subTest(fragment=damaged[-20:]), redirect_stderr(StringIO()) as error, \
                    patch.object(p, "read", side_effect=lambda file: damaged if file == path else original(file)):
                self.assertEqual(p.main(["--json"]), 2)
                self.assertIn("WINDOWS-CHECKS.md", json.loads(error.getvalue())["error"])

    def test_partial_is_never_complete(self):
        log = str(p.ROOT / "production/flight/WINDOWS.md")
        with redirect_stdout(StringIO()) as output:
            self.assertEqual(p.main(["--json", "--require-evidence", "--runtime-log", log]), 1)
        report = json.loads(output.getvalue())
        self.assertEqual(report["evidence_source"], "caller")
        self.assertEqual(report["evidence"]["runtime_log"], "SUPPLIED")
        for role in p.VIEWS:
            self.assertEqual(report["evidence"][role], "NOT SUPPLIED")

    def test_missing_local_checker_is_invalid_checkout(self):
        with patch.object(p, "ROOT", Path(__file__).resolve().parent), redirect_stderr(StringIO()) as error:
            self.assertEqual(p.main(["--json", "--require-evidence"]), 2)
        self.assertIn("check.py", json.loads(error.getvalue())["error"])

    def test_reject_invalid_input(self):
        with redirect_stderr(StringIO()):
            self.assertEqual(p.main(["--viewer", str(p.ROOT / "production/flight/WINDOWS.md")]), 2)
            self.assertEqual(p.main(["--lod", str(p.ROOT / "production")]), 2)
            self.assertEqual(p.main(["--require-evidence", "--reload", "missing shots/reload.png"]), 2)

    def test_reject_blank_or_binary_log(self):
        for text in (" \r\n", "\x00\x00", "A\x00B\x00"):
            with self.subTest(text=text), patch.object(p, "read", return_value=text):
                with self.assertRaisesRegex(ValueError, "UTF-8 runtime log"):
                    p.evidence({"runtime_log": Path("run.LOG")})

    def test_reject_truncated_or_mismatched_capture(self):
        png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        cases = ((".png", png, "end marker"), (".jpg", b"\xff\xd8\xff" + bytes(20), "end marker"),
                 (".jpg", png, "signature"))
        for kind, data, reason in cases:
            with self.subTest(kind=kind, reason=reason), self.assertRaisesRegex(ValueError, reason):
                p.check_capture(BytesIO(data), kind, "viewer")

    def test_capture_check_hashes_the_whole_file(self):
        production = p.ROOT / "production"
        review = json.loads(p.read(production / "COMPONENT_REGISTRY.json"))["reviews"][0]
        path = production / "evidence" / review["revision"] / review["captures"]["side"]
        self.assertEqual(p.digest(path, capture="side"), p.digest(path))

    def test_reject_renamed_capture(self):
        data = b"\xff\xd8\xff" + bytes(20) + b"\xff\xd9"
        with patch.object(p, "regular", side_effect=lambda x: x):
            with patch.object(Path, "open", side_effect=lambda *_: BytesIO(data)):
                with self.assertRaisesRegex(ValueError, "Identical capture bytes"):
                    p.evidence({"viewer": Path("test shots/first.JPEG"), "lod": Path("second.jpg")})

    def test_revision_mismatch(self):
        log = {"saved": p.SOURCE, "objects": 3, "packed": 1, "preserved": {"actions": 1}}
        inventory = {"source": p.SOURCE, "objects_in_file": 3, "packed_images": 1,
                     "actionNamesMatched": 1, "actions": ["action"]}
        with self.assertRaisesRegex(ValueError, "recorded V80"):
            p.identity("invalid", log, inventory)
        with self.assertRaisesRegex(ValueError, "count disagrees"):
            p.identity(p.SOURCE, log, dict(inventory, packed_images=0))

    def test_action_count_requires_distinct_names(self):
        log = {"saved": p.SOURCE, "objects": 3, "packed": 1, "preserved": {"actions": 2}}
        for actions in ("ab", ["a", "a"], ["a", " "]):
            inventory = {"source": p.SOURCE, "objects_in_file": 3, "packed_images": 1,
                         "actionNamesMatched": 2, "actions": actions}
            with self.subTest(actions=actions), self.assertRaisesRegex(ValueError, "distinct action names"):
                p.identity(p.SOURCE, log, inventory)


if __name__ == "__main__":
    unittest.main()
