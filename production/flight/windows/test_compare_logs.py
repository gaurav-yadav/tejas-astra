"""Synthetic regressions for the passive R3 reader. No DCS installation required."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import math
from pathlib import Path
import re
import tempfile
import unittest
import zipfile

if __package__:
    from . import compare_logs as cli, r3_log as r3
else:
    import compare_logs as cli
    import r3_log as r3


PREFIX = "2026-12-30 00:00:00.000 INFO    "
BANNER = PREFIX + "APP (Main): DCS/2.9.28.26385 (test)"
OBSERVER = PREFIX + "Scripting (Main): TEJAS_V80_OBS case="
PANEL = PREFIX + "TEJAS_V80_COCKPIT (Main): "
START = OBSERVER + "runway start"
PRIVATE = "PRIVATE_TEST_ONLY"


def row(t, flight=False, **values):
    args = dict(unit="TejasV80", occupied="true", life=16, air=str(flight).lower(),
                alt_m=20, agl_m=4, ground_mps=0, climb_mps=0, nose_y=0, right_y=0,
                a0=1, a3=1, a5=1, a11=0, a12=0, a15=0, a16=0, a17=0)
    args.update(values)
    return OBSERVER + f"runway t={t:.4f} " + " ".join(f"{k}={v}" for k, v in args.items())


def cockpit():
    return [
        *(PANEL + f"left tick={n} ias_ms=100 alt_m=30 rpm=65 fuel=2398 gear=2"
          for n in (1, 250, 500, 750)),
        *(PANEL + f"right tick={n} vertical_ms=5 mag_rad=-0.1 pitch_rad=0 bank_rad=0 radar_m=10"
          for n in (1, 100, 300)),
    ]


def sample(*rows):
    return r3.summarize(r3.scan([BANNER, START, *rows, *cockpit()]), "runway")


def runway_trace(fault=None):
    """Synthetic logger cadence for the two contact examples in LOG_CHECK.md."""
    lines = [BANNER, START]
    times = [.05 + i / 5 for i in range(101)] + [.05 + i for i in range(21, 301)]
    for t in times:
        gear = min(1, max(0, (14 - t) / 4, (t - 16) / 4))
        if (fault == "up_at_contact" and t >= 10) or (fault == "up_in_roll" and 26 <= t < 45):
            gear = 0
        moving = 4 <= t < 42
        if fault == "taxi" and 22 <= t < 28:
            moving = False
        lines.append(row(t, 8 <= t < 22, ground_mps=10 if moving else 0,
                         life=13 if fault == "up_at_contact" and t > 24 else 16,
                         a0=round(gear, 4), a3=round(gear, 4), a5=round(gear, 4)))
    return "\n".join([*lines, *cockpit()])


class PassiveLog(unittest.TestCase):
    def test_mission_contract(self):
        root = Path(__file__).parent / "phase7/Missions/TejasV80"
        for name, case in r3.CASES.items():
            with self.subTest(name=name), zipfile.ZipFile(root / f"TejasV80-{name}.miz") as miz:
                mission = miz.read("mission").decode()
                match = re.search(r'\btext = ("(?:\\.|[^\\"])*")', mission)
                code = json.loads(match[1])
                self.assertIn(f'local scenario = "{case}"', code)
                self.assertIn("TEJAS_V80_OBS case=", code)
                self.assertIn('tag .. " start"', code)
                self.assertIn("0,3,5,11,12,13,14,15,16,17,21,38", code)
                if name in r3.AIR_STARTS_M:
                    unit = re.search(r'\["alt"\] = ([\d.]+),\s+\["alt_type"\] = "BARO",'
                                     r'\s+\["skill"\] = "Player",', mission)
                    self.assertEqual(float(unit[1]), r3.AIR_STARTS_M[name])

    def test_separate_clocks_and_units(self):
        data = sample(row(.05, ground_mps=5), row(.25))
        self.assertEqual(data["issues"], [])
        first = data["first"]
        self.assertEqual((first["world_alt_m"], first["ground_mps"]), (20, 5))
        left = data["cockpit"]["left"][1]
        right = data["cockpit"]["right"][1]
        self.assertAlmostEqual(left["ias_kt"], 194.3844492)
        self.assertAlmostEqual(left["baro_ft"], 98.42519685)
        self.assertEqual(left["gear"], "down")
        self.assertEqual(right["pitch_deg"], 0)
        self.assertAlmostEqual(right["mag_deg"], 360 - math.degrees(.1))
        self.assertAlmostEqual(right["vs_fpm"], 984.2519685)
        self.assertAlmostEqual(right["radar_ft"], 32.80839895)
        self.assertNotIn("pitch_deg", first)

    def test_gear_boundaries(self):
        for value, expected in [(0, "up"), (.02, "up"), (.0201, "transit"),
                                (.9799, "transit"), (.98, "down"), (1, "down"),
                                ("na", "unknown"), (1.01, "unknown"), (-1, "unknown")]:
            with self.subTest(value=value):
                s = sample(row(.05, a0=value, a3=value, a5=value))
                self.assertEqual(s["first"]["gear"], expected)

    def test_gear_code_and_position_zero(self):
        log = r3.scan([BANNER, START, row(.05, a0=0, a3=0, a5=0),
                       cockpit()[0].replace("gear=2", "gear=0")])
        data = r3.summarize(log, "runway")
        self.assertEqual(data["first"]["gear"], "up")
        self.assertEqual(data["cockpit"]["left"][1]["gear"], "unknown")
        self.assertTrue(data["issues"])

    def test_transition_bounds_and_first_zero_after_contact(self):
        data = sample(row(.05), row(.25, True), row(.45, True),
                      row(.65, ground_mps=6), row(.85), row(1.05))
        self.assertEqual([(x["kind"], x["from_s"], x["to_s"]) for x in data["events"]],
                         [("airborne", .05, .25), ("contact", .45, .65), ("ground_zero", .85, .85)])
        self.assertEqual((data["air_samples"], data["ground_samples"]), (2, 4))
        self.assertFalse(sample(row(.05), row(.25))["events"])

    def test_fault_at_contact_even_if_both_ends_down(self):
        data = sample(row(.05), row(.25, True), row(.45, a3=0), row(.65))
        self.assertEqual(data["events"][1]["legs"], [1, 0, 1])
        self.assertIn("first ground sample", " ".join(data["issues"]))

    def test_no_event_across_missing_evidence(self):
        for bad in (row(.25, unit="absent"), row(.25, occupied="false"), row(.25, unit="other"),
                    row(.25, air="na"), row(.25).replace("t=0.2500", "t=nil"),
                    row(.25).replace("case=runway", "case=air"), row(.25) + " a0=0"):
            with self.subTest(bad=bad):
                data = sample(row(.05), bad, row(.45, True))
                self.assertFalse(data["events"])
                self.assertTrue(data["issues"])

    def test_no_event_across_missing_poll(self):
        data = sample(row(.05, True), row(.45))
        self.assertEqual(data["gaps"], 1)
        self.assertEqual(data["gap_windows_s"], [[.05, .45]])
        self.assertFalse(data["events"])

    def test_cadence_change(self):
        data = sample(*(row(.05 + i / 5) for i in range(101)), row(21.05), row(22.05))
        self.assertEqual(data["issues"], [])
        self.assertEqual(data["last_s"], 22.05)

    def test_missing_and_nonfinite_fields(self):
        data = sample(row(.05, climb_mps="na", ground_mps="nan", a11="inf",
                          a3="1e999", a17=-1.1, life=0), row(.25, a17=0))
        self.assertIsNone(data["first"]["a17"])
        self.assertEqual(data["surfaces"]["a17"], [0, 0])
        self.assertEqual(data["min_life"], 0)
        self.assertEqual(data["missing"]["gear"], 1)
        self.assertIsNone(data["first"]["ground_mps"])
        json.dumps(data, allow_nan=False)

    def test_bad_number_cannot_establish_a_stop(self):
        for bad in ("1e-999", "0.00001", "0e10"):
            data = sample(row(.05), row(.25, True), row(.45, ground_mps=bad))
            self.assertIsNone(data["last"]["ground_mps"])
            self.assertEqual(data["events"][-1]["kind"], "contact")
        self.assertIsNone(r3.number("1e-999"))
        self.assertEqual(r3.number("-0.0e+30"), 0)
        self.assertEqual(r3.number("1.5e-2"), .015)

    def test_life_and_surface_disagreement(self):
        data = sample(row(.05, a12=-.2, a16=-.2), row(.25, a11=.3, life=14))
        self.assertEqual(data["min_life"], 14)
        self.assertEqual(data["surfaces"]["a16"], [-.2, 0])
        self.assertIn("a11/a15", str(data["issues"]))
        self.assertNotIn("a12/a16", str(data["issues"]))
        self.assertIn("decreased", str(data["issues"]))

    def test_missing_observer(self):
        for lines in ([], cockpit(), [row(.05)], [PREFIX + "CHAT (Main): TEJAS_V80_OBS case=air start"],
                      [PREFIX + "CHAT (Main): Scripting: TEJAS_V80_OBS case=air start"],
                      [PREFIX + "Scripting: TEJAS_V80_OBS case=test start"]):
            with self.assertRaises(r3.LogError):
                r3.scan(lines)

    def test_quotes_and_damaged_start(self):
        data = r3.scan([BANNER, START, row(.05), *cockpit(), "CHAT: " + START,
                        "CHAT: " + BANNER, "CHAT: " + cockpit()[0]])
        self.assertEqual(len(data.runs), 1)
        self.assertEqual(data.version, "2.9.28.26385")
        self.assertFalse(data.ambiguous_panel)
        self.assertIn("No time history", str(r3.summarize(data, "runway")["issues"]))
        with self.assertRaisesRegex(r3.LogError, "Damaged"):
            sample(row(.05), OBSERVER + " runway start", row(.25, True))

    def test_nonmonotonic_rows(self):
        for end in (.25, .05):
            with self.assertRaisesRegex(r3.LogError, "backwards"):
                sample(row(.05), row(.25), row(end))

    def test_ambiguous_panel(self):
        for extra in [START, *cockpit(), PANEL + "left tick=6"]:
            log = r3.scan([BANNER, START, row(.05), *cockpit(), extra])
            data = r3.summarize(log, "runway", 1)
            self.assertEqual(data["cockpit"], {})
            self.assertIn("attribution", str(data["issues"]))

    def test_reject_launch_header_after_observations(self):
        for bad in ([BANNER, BANNER, START], [START, row(.05), BANNER, *cockpit()],
                    [cockpit()[0], BANNER, START], [BANNER, START, row(.05), BANNER, row(.25)]):
            with self.assertRaisesRegex(r3.LogError, "launch headers"):
                r3.scan(bad)

    def test_single_launch_early_cockpit_and_invalid_values(self):
        early = cockpit()[0].replace("ias_ms=100", "ias_ms=nil").replace("fuel=2398", "fuel=0")
        data = r3.summarize(r3.scan([BANNER, early, START, row(.05)]), "runway")
        self.assertEqual(data["cockpit"]["left"][1]["fuel_kg"], 0)
        self.assertIsNone(data["cockpit"]["left"][1]["ias_kt"])
        self.assertIn("ias_kt", str(data["issues"]))
        self.assertIn("250, 500, 750", str(data["issues"]))

    def test_empty_unoccupied_or_truncated_after_start(self):
        for lines in ([], [row(.05, occupied="false")], [row(.05, unit="absent")]):
            data = sample(*lines)
            self.assertIsNone(data["first"])
            self.assertIn("No occupied", str(data["issues"]))


class CommandLine(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.a = Path(folder.name) / (PRIVATE + " spaces ü.log")
        self.b = self.a.with_name("other.log")
        self.lines = [BANNER, START, row(.05), row(.25, a11=.4, a15=.4), *cockpit()]
        for path in self.a, self.b:
            path.write_bytes("\r\n".join(self.lines).encode("utf-8-sig"))

    def call(self, *args, code=0):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            actual = cli.main([str(x) for x in args])
        self.assertEqual(actual, code, err.getvalue() + out.getvalue()[:300])
        text = out.getvalue() + err.getvalue()
        self.assertNotIn(PRIVATE, text)
        self.assertNotIn(self.a.name, text)
        if code == 2:
            self.assertFalse(out.getvalue())
        else:
            self.assertFalse(err.getvalue())
        return text

    def test_full_match_and_no_side_effects(self):
        self.b.write_bytes("\r\n".join(self.lines).replace("00:00:00", "00:15:00").encode("utf-8-sig"))
        before = {x: x.read_bytes() for x in self.a.parent.iterdir()}
        data = json.loads(self.call("--mission", "runway", self.a, self.b, "--json"))
        self.assertEqual(data["runs"]["A"], data["runs"]["B"])
        self.assertEqual(len(data["cockpit_deltas"]), 7)
        self.assertFalse(data["needs_review"])
        self.assertTrue(all(d == 0 for row in data["cockpit_deltas"] for d in row["b_minus_a"].values()))
        self.assertEqual(before, {x: x.read_bytes() for x in self.a.parent.iterdir()})

    def test_duplicate_copy_and_argument_order(self):
        data = json.loads(self.call("--mission", "runway", self.a, "--run", 1, self.b,
                                    "--other-run", 1, "--json", code=1))
        self.assertIn("Byte-identical", str(data["review"]))
        self.assertFalse(data["cockpit_deltas"])
        self.call("--mission", "runway", self.a, self.b, self.a, code=2)
        self.call("--mission", self.a, code=2)
        self.call("--list", self.a, "--run", self.a, code=2)

    def test_small_jitter_is_different_from_missed_coverage(self):
        self.b.write_text("\n".join(self.lines).replace("0.0500", "0.0501").replace("0.2500", "0.2499"))
        text = self.call("--mission", "runway", self.a, self.b)
        self.assertNotIn("starts later", text)
        self.assertNotIn("ends earlier", text)

    def test_constant_life_difference_and_motion_against_a_stop(self):
        self.b.write_text("\n".join(self.lines).replace("life=16", "life=12").replace("ground_mps=0", "ground_mps=5"))
        out = self.call("--mission", "runway", self.a, self.b, code=1)
        self.assertIn("Initial life", out)
        self.assertIn("last ground speed", out)

    def test_other_run_must_be_real_and_distinct(self):
        for args in ((self.a, self.a), (self.a, "--other-run", 1), (self.a, "--run", 0),
                     (self.a, self.b, "--other-run", 2), (self.a.parent,), (self.a, self.a.parent)):
            self.call("--mission", "runway", *args, code=2)
        self.call("--list", self.a, self.b, code=2)
        self.call(self.a, code=2)

    def test_case_air_is_a_declaration_only(self):
        def trace(height):
            samples = [row(t, True, a0=0, a3=0, a5=0, alt_m=height) for t in (.05, .25)]
            return "\n".join([BANNER, OBSERVER + "air start", *samples, *cockpit()]).replace("case=runway", "case=air")
        self.a.write_text(trace(1500))
        self.call("--mission", "runway", self.a, code=2)
        self.call("--mission", "air", self.a, self.b, code=2)
        air = json.loads(self.call("--mission", "air", self.a, "--json"))
        approach = json.loads(self.call("--mission", "approach", self.a, "--json", code=1))
        self.assertNotEqual(air["declared_mission"], approach["declared_mission"])
        self.assertEqual(air["runs"]["A"]["case"], approach["runs"]["A"]["case"])
        self.assertIn("world altitude", str(approach["runs"]["A"]["issues"]))
        self.b.write_text(trace(250))
        self.assertIn("shared", self.call("--mission", "approach", self.b))
        mixed = json.loads(self.call("--mission", "air", self.a, self.b, "--json", code=1))
        self.assertIn("Initial altitudes", str(mixed["review"]))
        self.assertFalse(mixed["cockpit_deltas"])

    def test_multiple_starts_and_explicit_reload(self):
        self.a.write_text("\n".join(self.lines + [START, row(.05, life=15), *cockpit()]))
        starts = json.loads(self.call("--list", self.a, "--json"))["starts"]
        self.assertEqual([x["line"] for x in starts], [2, len(self.lines) + 1])
        self.assertIn("run=2", self.call("--list", self.a))
        self.call("--mission", "runway", self.a, code=2)
        self.call("--mission", "runway", self.b, self.a, code=2)
        pair = json.loads(self.call("--mission", "runway", self.a, self.a, "--run", 1,
                                    "--other-run", 2, "--json", code=1))
        self.assertEqual(pair["runs"]["A"]["min_life"], 16)
        self.assertEqual(pair["runs"]["B"]["min_life"], 15)
        self.assertEqual(pair["runs"]["B"]["rows"], 1)
        self.assertFalse(pair["cockpit_deltas"])

    def test_wrong_log_and_missing_path_are_private(self):
        self.a.write_text(PRIVATE + " " + str(self.a))
        self.call("--mission", "runway", self.a, code=2)
        self.a.unlink()
        self.call("--list", self.a, code=2)
        self.call("--mission", "runway", self.b, self.a, code=2)

    def test_relevant_data_only(self):
        self.a.write_bytes(b"\xff\x78\xcf" + (PRIVATE + "\n" + "\n".join(self.lines)
                           .replace("rpm=65", "rpm=" + PRIVATE)
                           .replace("a0=1", "a0=1 path=" + PRIVATE)).encode())
        for args in ([], ["--json"]):
            text = self.call("--mission", "runway", self.a, *args, code=1)
            self.assertIn("rpm_pct", text)
            self.assertNotIn("Scripting (Main)", text)

    def test_legacy_prefix_utf16_and_case(self):
        body = "\r\n".join(self.lines).replace(" (Main)", "").replace("Scripting:", "SCRIPTING:")
        self.a.write_bytes(body.encode("utf-16"))
        self.assertIn("Occupied 2/2", self.call("--mission", "runway", self.a))

    def test_alerts_on_missing_event_and_flat_controls(self):
        self.a.write_text("\n".join([*self.lines, row(.45, True), row(.65)]))
        self.b.write_text("\n".join([BANNER, START, row(.05), row(.25), *cockpit()]))
        out = self.call("--mission", "runway", self.a, self.b, code=1)
        for phrase in ("ends earlier", "a11 moved", "Fewer contact", "ground_zero", "Manual review"):
            self.assertIn(phrase, out)
        self.assertNotIn("PASS", out)

    def test_circuit_requires_an_ordered_runway_sequence(self):
        up = dict(a0=0, a3=0, a5=0)
        flight = [BANNER, START, row(.05), row(.25, ground_mps=3), row(.45, True),
                  row(.65, True, **up), row(.85, True), row(1.05, ground_mps=3), row(1.25)]
        self.a.write_text("\n".join([*flight, *cockpit()]))
        args = ["--mission", "runway", "--circuit", self.a]
        data = json.loads(self.call(*args, "--json"))
        self.assertEqual(data["runs"]["A"]["circuit_samples_s"], {
            "initial_zero": .05, "moving_before": .25, "airborne": .45, "gear_up_in_air": .65,
            "gear_down_in_air": .85, "ground_again": 1.05, "moving_after": 1.05, "zero_after_roll": 1.25})
        self.assertIn("Runway samples (s)", self.call(*args))
        self.assertIn("Missing runway", self.call(*args, self.b, code=1))
        for bad in [flight + [row(1.45, True)], flight[:3] + flight[4:],
                    flight[:3] + [row(.25, occupied="false")] + flight[4:],
                    flight[:4] + [row(.45, air="na")] + flight[5:]]:
            self.a.write_text("\n".join([*bad, *cockpit()]))
            self.assertIn("Circuit sequence withheld", self.call(*args, code=1))
        self.call("--mission", "approach", "--circuit", self.a, code=2)
        self.call("--list", "--circuit", self.a, code=2)

    def test_no_gear_cycle_or_rollout_from_single_touch(self):
        flight = [BANNER, START, row(.05), row(.25, ground_mps=3), row(.45, True),
                  row(.65, True, a0=0, a3=0, a5=0), row(.85), *cockpit()]
        self.a.write_text("\n".join(flight))
        data = json.loads(self.call("--mission", "runway", "--circuit", self.a, "--json", code=1))
        run = data["runs"]["A"]
        for field in ("gear_down_in_air", "moving_after", "zero_after_roll"):
            self.assertIsNone(run["circuit_samples_s"][field])
        self.assertEqual(run["events"][-1]["kind"], "ground_zero")

    def test_documented_contact_example(self):
        self.a.write_text(runway_trace())
        self.b.write_text(runway_trace("up_at_contact"))
        args = ["--mission", "runway", "--circuit", self.a]
        self.assertIn("contact observed [21.05, 22.05] s | gear down 1/1/1", self.call(*args))
        pair = json.loads(self.call(*args, self.b, "--json", code=1))
        for run in pair["runs"].values():
            self.assertEqual(run["occupied"], 381)
            touch = run["events"][1]
            self.assertEqual((touch["kind"], touch["from_s"], touch["to_s"]), ("contact", 21.05, 22.05))
        self.assertEqual(pair["runs"]["B"]["events"][1]["legs"], [0, 0, 0])
        self.assertEqual(pair["runs"]["B"]["min_life"], 13)
        self.assertIn("life decreased", str(pair["runs"]["B"]["issues"]))

    def test_gear_up_during_roll_and_later_taxi(self):
        self.a.write_text(runway_trace())
        args = ["--mission", "runway", "--circuit", self.a, self.b, "--json"]
        self.b.write_text(runway_trace("up_in_roll"))
        b = json.loads(self.call(*args, code=1))["runs"]["B"]
        self.assertIn("on ground at 26.0500", str(b["issues"]))
        self.assertEqual(b["events"][1]["gear"], "down")
        self.assertEqual(b["last"]["gear"], "down")
        self.b.write_text(runway_trace("taxi"))
        b = json.loads(self.call(*args, code=1))["runs"]["B"]
        self.assertEqual(b["events"][2]["to_s"], 22.05)
        self.assertIsNone(b["circuit_samples_s"]["moving_after"])
        self.assertIsNone(b["circuit_samples_s"]["zero_after_roll"])

    def test_no_cross_version_deltas(self):
        for header in ("", BANNER.replace("2.9", "3.0")):
            self.b.write_text("\n".join([header, *self.lines[1:]]))
            data = json.loads(self.call("--mission", "runway", self.a, self.b, "--json", code=1))
            self.assertFalse(data["cockpit_deltas"])
            self.assertIn("versions", str(data["review"]))

    def test_numeric_changes_require_shared_tick_and_valid_readings(self):
        fewer = self.lines[:-1]
        self.b.write_text("\n".join(fewer).replace("rpm=65", "rpm=70")
                          .replace("fuel=2398", "fuel=nil").replace("mag_rad=-0.1", "mag_rad=0.1"))
        data = json.loads(self.call("--mission", "runway", self.a, self.b, "--json", code=1))
        changes = {(d["device"], d["tick"]): d["b_minus_a"] for d in data["cockpit_deltas"]}
        self.assertEqual(changes["left", 250]["rpm_pct"], 5)
        self.assertNotIn("fuel_kg", changes["left", 1])
        self.assertAlmostEqual(changes["right", 1]["mag_deg"], math.degrees(.2), places=4)
        self.assertNotIn(("right", 300), changes)

    def test_mission_source_bare_markers_and_no_time_reconstruction(self):
        lines = [START.replace(PREFIX + "Scripting (Main): ", ""),
                 row(.05).replace(PREFIX + "Scripting (Main): ", "")]
        self.a.write_text("\n".join(lines))
        data = json.loads(self.call("--mission", "runway", self.a, "--json", code=1))
        self.assertEqual(data["runs"]["A"]["occupied"], 1)
        self.assertFalse(data["runs"]["A"]["cockpit"])


if __name__ == "__main__":
    unittest.main()
