"""Offline evidence check for one or two saved TejasV80 R3 DCS logs."""
import argparse
import filecmp
import json
from pathlib import Path
import sys

if __package__:
    from . import r3_log as r3
else:
    import r3_log as r3


LIMITS = ("Manual review still required for pilot inputs, a continuous circuit and a full stop. "
          "Cockpit ticks and observer times are separate.")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # Default argparse diagnostics may include users' full Saved Games paths.
        raise r3.LogError("Invalid arguments. Use --help for missions, options and file order.")


def differences(a, b):
    """Return review cues, never a score or an aircraft performance verdict."""
    notes, deltas = [], []
    if not a["first"] or not b["first"]:
        return ["Comparison withheld. Both runs need occupied samples."], deltas
    if a["dcs"] != b["dcs"] or not a["dcs"]:
        return ["Comparison withheld. Verify matching DCS versions."], deltas
    if a["last"]["t"] - b["last"]["t"] > 0.01:
        notes.append("B ends earlier. Check coverage before comparing events.")
    if b["first"]["t"] - a["first"]["t"] > 0.01:
        notes.append("B starts later. Compare the first occupied samples.")
    alt_a, alt_b = a["first"]["world_alt_m"], b["first"]["world_alt_m"]
    if None not in (alt_a, alt_b) and abs(alt_a - alt_b) >= r3.AIR_START_SEPARATION_M / 2:
        return ["Comparison withheld. Initial altitudes differ widely. Verify both mission files."], deltas
    if b["first"]["air"] != a["first"]["air"]:
        notes.append("Initial airborne flags differ. Check mission identity.")
    if b["first"]["gear"] != a["first"]["gear"]:
        notes.append("Initial gear states differ.")
    if b["last"]["gear"] != a["last"]["gear"]:
        notes.append("Final gear states differ. Check the end of each observation window.")
    if b["first"]["life"] != a["first"]["life"]:
        notes.append("Initial life values differ. Check both starting states.")
    for when in ("first", "last"):
        sa, sb = a[when]["ground_mps"], b[when]["ground_mps"]
        if None not in (sa, sb) and (sa == 0) != (sb == 0):
            notes.append(f"Only one {when} ground speed reads zero. Check coverage and motion.")
    for kind in ("airborne", "contact", "ground_zero"):
        observed_a = sum(e["kind"] == kind for e in a["events"])
        observed_b = sum(e["kind"] == kind for e in b["events"])
        if observed_a > observed_b:
            notes.append(f"Fewer {kind} observations in B. Check duration and inputs.")
        if observed_b > observed_a:
            notes.append(f"More {kind} observations in B. Check for extra transitions.")
    for state in ("up", "down"):
        seen_a, seen_b = (any(x["gear"] == state for x in run["gear_changes"]) for run in (a, b))
        if seen_a and not seen_b:
            notes.append(f"Gear {state} seen only in A. Check command and coverage.")
    for name, span in a["surfaces"].items():
        other = b["surfaces"][name]
        if span and span[0] != span[1] and other and other[0] == other[1]:
            notes.append(f"{name} moved in A and stayed flat in B. Confirm matching inputs.")

    # Separate device clocks. Compare only the identical channel and tick.
    for side, ticks in r3.TICKS.items():
        for tick in ticks:
            before = a["cockpit"].get(side, {}).get(tick)
            after = b["cockpit"].get(side, {}).get(tick)
            if before and after:
                if side == "left" and before["gear"] != after["gear"]:
                    notes.append(f"Left gear code differs at device tick {tick}.")
                values = {}
                for name, value in before.items():
                    if name == "gear" or value is None or after[name] is None:
                        continue
                    diff = after[name] - value
                    if name in ("mag_deg", "bank_deg"):
                        diff = (diff + 180) % 360 - 180
                    values[name] = round(diff, 4)
                if values:
                    deltas.append(dict(device=side, tick=tick, b_minus_a=values))
    return notes, deltas


def report(args):
    if args.list and (args.other or args.mission or args.circuit or args.run is not None
                      or args.other_run is not None):
        raise r3.LogError("Use --list with one saved log and no run or mission selection.")
    if not args.list and not args.mission:
        raise r3.LogError("Declare --mission runway, air or approach from the actual mission filename.")
    if args.other_run is not None and not args.other:
        raise r3.LogError("--other-run requires a second saved log.")
    if args.circuit and args.mission != "runway":
        raise r3.LogError("--circuit needs --mission runway.")
    source = r3.read(args.log)
    if args.list:
        return {"starts": [run.identity(i) for i, run in enumerate(source.runs, 1)]}

    a = r3.summarize(source, args.mission, args.run, args.circuit)
    runs = {"A": a}
    notes, deltas = [], []
    if args.other:
        try:
            same = args.log.samefile(args.other)
        except OSError:
            raise r3.LogError("Cannot identify the second saved log.") from None
        second = source if same else r3.read(args.other)
        b = r3.summarize(second, args.mission, args.other_run, args.circuit)
        if same and a["run"] == b["run"]:
            raise r3.LogError("Both selections refer to the same run.")
        runs["B"] = b
        try:
            duplicate = a["run"] == b["run"] and filecmp.cmp(args.log, args.other, shallow=False)
        except OSError:
            raise r3.LogError("Cannot compare both saved files.") from None
        if duplicate:
            notes.append("Comparison withheld. Byte-identical copies of the same selected run.")
        else:
            notes, deltas = differences(a, b)
    return dict(declared_mission=f"TejasV80-{args.mission}.miz", runs=runs,
                review=notes, cockpit_deltas=deltas, limits=LIMITS,
                needs_review=bool(notes or any(r["issues"] for r in runs.values())))


def fmt(value):
    if value is None:
        return "?"
    if isinstance(value, list):
        return "/".join(map(fmt, value))
    if isinstance(value, float):
        return f"{value:.4f}".rstrip("0").rstrip(".") if abs(value) < 1e8 else f"{value:.4g}"
    return str(value)


def describe(data):
    return "  ".join(f"{k}={fmt(v)}" for k, v in data.items())


def text_report(data):
    if "starts" in data:
        print("R3 observer starts in file order. case=air can mean air start OR approach.")
        for start in data["starts"]:
            print(describe(start))
        return
    print("R3 log evidence | declared mission", data["declared_mission"])
    print("Observer times in seconds | legs nose/right/left | ? = missing")
    if data["declared_mission"] != "TejasV80-runway.miz":
        print("case=air is shared. Verify each filename from your run notes.")
    for key, run in data["runs"].items():
        print(f"\n{key} | DCS {run['dcs'] or 'unconfirmed'} | run {run['run']} at line {run['line']}")
        print(f"  Occupied {run['occupied']}/{run['rows']} | air {run['air_samples']} | "
              f"ground {run['ground_samples']} | gaps {run['gaps']} | minimum life {fmt(run['min_life'])}")
        for start, end in run["gap_windows_s"]:
            print(f"  Observer gap {fmt(start)} to {fmt(end)} s")
        for when in ("first", "last"):
            row = run[when]
            if row:
                print(" ", when, describe({k: v for k, v in row.items() if k not in r3.SURFACES}))
        if run["missing"]:
            print("  Missing samples by field", describe(run["missing"]))
        if not run["events"]:
            print("  No air/ground transition observed.")
        for event in run["events"]:
            interval = f"[{fmt(event['from_s'])}, {fmt(event['to_s'])}]"
            if event["kind"] == "ground_zero":
                interval = fmt(event["to_s"])
            print(f"  {event['kind']} observed {interval} s | gear {event['gear']} {fmt(event['legs'])}")
        if run.get("circuit_samples_s"):
            print("  Runway samples (s)", describe(run["circuit_samples_s"]))
        if run["occupied"]:
            print("  Gear", "  ".join(f"{fmt(s['t_s'])}s {s['gear']}" for s in run["gear_changes"]))
            print("  Visual range", "  ".join(
                f"{k}=" + ("..".join(map(fmt, v)) if v else "?") for k, v in run["surfaces"].items()))
        for side in r3.TICKS:
            for tick, sample in run["cockpit"].get(side, {}).items():
                print(f"  {side} {tick}", describe(sample))
        for message in run["issues"]:
            print("  REVIEW", message)
    if data["cockpit_deltas"]:
        print("\nCockpit B minus A at matching device ticks. Confirm conditions and inputs.")
        for d in data["cockpit_deltas"]:
            print(f"  {d['device']} {d['tick']}", describe(d["b_minus_a"]))
    for note in data["review"]:
        print("REVIEW", note)
    print("\n" + data["limits"])


def main(argv=None):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("log", type=Path, help="local copy of dcs.log (A)")
    parser.add_argument("other", type=Path, nargs="?", help="optional second log (B)")
    parser.add_argument("--list", action="store_true", help="show observer starts in one file")
    parser.add_argument("--mission", choices=r3.CASES, help="confirm the same mission for all inputs")
    parser.add_argument("--circuit", action="store_true", help="look for a full runway flight sequence")
    parser.add_argument("--run", type=int, help="observer start in A, counting from 1")
    parser.add_argument("--other-run", type=int, help="observer start in B, counting from 1")
    parser.add_argument("--json", action="store_true", help="print structured data only")
    try:
        args = parser.parse_intermixed_args(argv)
        data = report(args)
    except r3.LogError as exc:
        print("Log check:", exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(data, indent=2, allow_nan=False))
    else:
        text_report(data)
    return int(data.get("needs_review", False))


if __name__ == "__main__":
    sys.exit(main())
