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
    from .r3_example import BANNER, OBSERVER, PANEL, PREFIX, START, cockpit, row, runway_trace
else:
    import compare_logs as cli
    import r3_log as r3
    from r3_example import BANNER, OBSERVER, PANEL, PREFIX, START, cockpit, row, runway_trace


PRIVATE = "PRIVATE_TEST_ONLY"


def sample(*rows):
    return r3.summarize(r3.scan([BANNER, START, *rows, *cockpit()]), "runway")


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

    def test_unknown_position_does_not_confirm_raised_gear(self):
        data = sample(row(.05, a3="na"), row(.25, True), row(.45, a3="na"))
        self.assertEqual(data["events"][1]["gear"], "unknown")
        self.assertIn("Incomplete gear evidence", str(data["issues"]))
        self.assertNotIn("not fully down", str(data["issues"]))
        self.assertNotIn("differs from the declared start", str(data["issues"]))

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

    def test_airborne_ranges_exclude_ground_and_absent_occupant(self):
        data = sample(row(.05, alt_m=900), row(.25, True, alt_m=100, ground_mps=11, climb_mps=3),
                      row(.45, True, occupied="false", ground_mps=120, climb_mps=-90),
                      row(.65, True, alt_m=90, ground_mps=12, climb_mps=-1))
        self.assertEqual(data["in_air"]["world_alt_m"], dict(low=90, low_s=.65, high=100, high_s=.25))
        self.assertEqual(data["in_air"]["ground_mps"]["high"], 12)
        self.assertEqual(data["in_air"]["climb_mps"]["low"], -1)
        self.assertNotIn("trace", data)
        self.assertEqual(sample(row(.05))["in_air"], {})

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
        for first, last in [("0.0501", "0.2499"), ("0.0600", "0.2400")]:
            self.b.write_text("\n".join(self.lines).replace("0.0500", first).replace("0.2500", last))
            text = self.call("--mission", "runway", self.a, self.b)
            self.assertNotIn("starts later", text)
            self.assertNotIn("ends earlier", text)
        self.b.write_text("\n".join(self.lines).replace("0.2500", "0.2399"))
        self.assertIn("ends earlier", self.call("--mission", "runway", self.a, self.b, code=1))

    def test_constant_life_difference_and_motion_against_a_stop(self):
        self.b.write_text("\n".join(self.lines).replace("life=16", "life=12").replace("ground_mps=0", "ground_mps=5"))
        out = self.call("--mission", "runway", self.a, self.b, code=1)
        self.assertIn("Initial life", out)
        self.assertIn("last ground speed", out)

    def test_missing_signals_are_not_a_difference_or_a_stuck_surface(self):
        self.b.write_text("\n".join([BANNER, START, row(.05, a3="na", air="na", life="na", a11="na"),
                                     row(.25, a3="na", a15="na"),
                                     *[l.replace("gear=2", "gear=0") for l in cockpit()]]))
        data = json.loads(self.call("--mission", "runway", self.a, self.b, "--json", code=1))
        self.assertTrue(data["runs"]["B"]["issues"])
        self.assertEqual(data["review"], [])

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
        self.b.write_text(trace(1499))
        wrong = json.loads(self.call("--mission", "approach", self.a, self.b, "--json", code=1))
        self.assertFalse(wrong["can_overlay"])
        self.assertFalse(wrong["cockpit_deltas"])

    def test_missing_initial_altitude_and_exact_difference_boundary(self):
        def air_log(first, second):
            lines = [BANNER, OBSERVER + "air start", *cockpit()]
            for t, height in ((.05, first), (.25, second), (.45, 250)):
                lines.append(row(t, True, a0=0, a3=0, a5=0, alt_m=height).replace("case=runway", "case=air"))
            return "\n".join(lines)
        self.a.write_text(air_log(250, 250))
        args = ["--mission", "approach", self.a, self.b, "--json"]
        for value in (1500, "na"):
            self.b.write_text(air_log("na", value))
            pair = json.loads(self.call(*args, code=1))
            self.assertFalse(pair["can_overlay"])
            self.assertFalse(pair["cockpit_deltas"])
        self.b.write_text(air_log("na", 250))
        pair = json.loads(self.call(*args, code=1))
        self.assertTrue(pair["can_overlay"])
        self.assertEqual(pair["runs"]["B"]["start_alt_s"], .25)
        self.a.write_text(air_log(880.0003, 880))
        self.b.write_text(air_log(1505.0003, 1505))
        pair = json.loads(self.call("--mission", "air", self.a, self.b, "--json", code=1))
        self.assertFalse(pair["can_overlay"])
        self.assertIn("Initial altitudes", str(pair["review"]))

    @staticmethod
    def chart_data(path):
        page = path.read_text(encoding="utf-8")
        data = re.search('<script type="application/json" id="observations">(.+?)</script>', page)
        return json.loads(data[1])

    def test_local_chart_has_no_raw_paths_or_log_lines(self):
        target = self.a.with_suffix(".html")
        self.a.write_text(PRIVATE + "\n" + runway_trace())
        self.b.write_text(runway_trace("up_at_contact"))
        args = ["--mission", "runway", "--circuit", self.a, self.b, "--html", target]
        self.call(*args, code=1)
        page = target.read_text(encoding="utf-8")
        for token in (PRIVATE, str(self.a), str(self.b), "Scripting (Main)", "@@REPORT@@", "src=", "fetch("):
            self.assertNotIn(token, page)
        self.assertIn("default-src 'none'", page)
        result = self.chart_data(target)
        self.assertTrue(result["can_overlay"])
        self.assertEqual(len(result["runs"]["A"]["trace"]), 381)
        self.assertEqual(result["runs"]["B"]["trace"][-1]["a3"], 0)
        self.call(*args, code=2)
        self.assertEqual(target.read_text(encoding="utf-8"), page)

    def test_chart_does_not_bridge_missing_occupancy_or_time(self):
        target = self.a.with_suffix(".html")
        self.a.write_text("\n".join([BANNER, START, row(.05), row(.25), row(.45, occupied="false"),
                                     row(.65), row(1.05), row(1.25, a3="na"), *cockpit()]))
        self.call("--mission", "runway", self.a, "--html", target, code=1)
        trace = self.chart_data(target)["runs"]["A"]["trace"]
        self.assertEqual([p["t"] for p in trace], [.05, .25, .65, 1.05, 1.25])
        self.assertEqual([p["break_before"] for p in trace], [True, False, True, True, False])
        self.assertIsNone(trace[-1]["a3"])

    def test_unusable_selection_cannot_create_chart(self):
        target = self.a.with_suffix(".html")
        self.call("--mission", "air", self.a, "--html", target, code=2)
        self.call("--mission", "runway", self.a, "--json", "--html", target, code=2)
        self.call("--list", self.a, "--html", target, code=2)
        self.call("--mission", "runway", self.a, "--html", self.a, code=2)
        self.assertFalse(target.exists())

    def test_cannot_compare_marked_synthetic_with_unmarked(self):
        self.a.write_text("  SYNTHETIC LOG - NO DCS EXECUTION.\n" + "\n".join(self.lines))
        self.assertTrue(json.loads(self.call("--list", self.a, "--json"))["synthetic"])
        self.assertIn("SYNTHETIC EXAMPLE", self.call("--list", self.a))
        path = self.a.with_suffix(".html")
        text = self.call("--mission", "runway", self.a, self.b, "--html", path, code=1)
        data = self.chart_data(path)
        self.assertIn("SYNTHETIC EXAMPLE", text)
        self.assertTrue(data["runs"]["A"]["synthetic"])
        self.assertFalse(data["can_overlay"])
        self.assertFalse(data["cockpit_deltas"])

    def test_example_cannot_read_real_inputs(self):
        path = self.a.with_suffix(".html")
        for args in ((self.a,), ("--mission", "runway"), ("--list",), ("--run", 1), ("--circuit",)):
            self.call("--example", *args, "--html", path, code=2)
            self.assertFalse(path.exists())
        self.call("--example", "--html", path, code=1)
        example = self.chart_data(path)
        self.assertTrue(example["can_overlay"])
        self.assertTrue(example["needs_review"])
        for run in example["runs"].values():
            self.assertTrue(run["synthetic"])
            self.assertEqual(len(run["trace"]), 381)
        self.assertEqual(example["runs"]["B"]["events"][1]["gear"], "up")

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
