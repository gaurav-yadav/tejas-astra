"""Read only the passive observations written by the three V80 Phase 7 R3 missions.

No log lines, usernames or arbitrary fields belong in the report. The mission
observer and the two cockpit devices run on three different clocks.
"""
from collections import Counter
from dataclasses import dataclass, field
from itertools import groupby
import math
import re


class LogError(ValueError):
    """A fixed diagnostic safe to print without including log text or a path."""


CASES = {"runway": "runway", "air": "air", "approach": "air"}
# Player-unit alt fields in the two .miz files. Only a check for swapped runs.
AIR_STARTS_M = {"air": 1500, "approach": 250}
AIR_START_SEPARATION_M = AIR_STARTS_M["air"] - AIR_STARTS_M["approach"]
TICKS = {"left": (1, 250, 500, 750), "right": (1, 100, 300)}
SURFACES = ("a11", "a12", "a15", "a16", "a17")
LEGS = ("a0", "a3", "a5")
GEAR = ("unknown", "up", "down", "transit")
# Accept bare markers or DCS INFO messages. Quoted markers in other channels
# (for example chat or a script error) do not start a run.
PREFIX = r"^(?:(?:\d{4}-\d\d-\d\d\s+)?\d\d:\d\d:\d\d(?:\.\d+)?\s+)?(?:INFO\s+)?"
THREAD = r"(?: \([^)]*\))?"
VERSION = re.compile(PREFIX + r"(?:APP|DCS)" + THREAD + r":\s*DCS/([0-9]+(?:\.[0-9]+){2,5})\b")
OBS = re.compile(PREFIX + r"(?:(?i:scripting)" + THREAD + r":\s*)?TEJAS_V80_OBS\b(.*)")
SCENARIO = re.compile(r"\s+case=(runway|air)\s+(.+)")
PANEL = re.compile(PREFIX + r"TEJAS_V80_COCKPIT" + THREAD + r":?\s+(left|right)\s+(.+)")
NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
OBS_NUMBER = re.compile(r"-?[0-9]+(?:\.[0-9]{1,4})?")


def number(token, low=-math.inf, high=math.inf):
    if not token or len(token) > 48 or not NUMBER.fullmatch(token):
        return None
    value = float(token)
    if value == 0 and re.search("[1-9]", token.lower().partition("e")[0]):
        return None  # Underflow cannot establish a real zero.
    if math.isfinite(value) and low <= value <= high:
        return value
    return None


def fields(payload):
    data = {}
    for pair in payload.split():
        key, sep, value = pair.partition("=")
        if not sep or key in data:
            return {}
        data[key] = value
    return data


def observation(token, low=-math.inf, high=math.inf):
    # The mission prints fixed-point numbers to four places. Only the cockpit
    # devices use tostring(), which can legitimately emit scientific notation.
    if token and len(token) <= 48 and OBS_NUMBER.fullmatch(token):
        return number(token, low, high)
    return None


def gear_state(positions):
    if None in positions:
        return "unknown"
    if max(positions) <= 0.02:
        return "up"
    if min(positions) >= 0.98:
        return "down"
    return "transit"


@dataclass
class Run:
    case: str
    line: int
    rows: list = field(default_factory=list)
    issues: set = field(default_factory=set)

    def add(self, case, payload):
        if case != self.case:
            self.issues.add("Observer case changed without a new start.")
            self.rows.append(None)
            return
        data = fields(payload)
        t = observation(data.get("t"), 0)
        if t is None:
            self.issues.add("Unreadable observer sample or missing time.")
            self.rows.append(None)
            return
        row = {"t": t}
        self.rows.append(row)
        if data.get("unit") != "TejasV80":
            self.issues.add("TejasV80 was absent or unidentified in some samples.")
            return
        if data.get("occupied") != "true":
            self.issues.add("Some samples lack a confirmed occupied seat.")
            return
        row["air"] = {"true": True, "false": False}.get(data.get("air"))
        row["life"] = observation(data.get("life"), 0)
        row["ground_mps"] = observation(data.get("ground_mps"), 0)
        row["climb_mps"] = observation(data.get("climb_mps"))
        row["world_alt_m"] = observation(data.get("alt_m"))
        row["agl_m"] = observation(data.get("agl_m"))
        row["legs"] = [observation(data.get(key), 0, 1) for key in LEGS]
        row["gear"] = gear_state(row["legs"])
        for key in SURFACES:
            row[key] = observation(data.get(key), -1, 1)

    def identity(self, index):
        times = [row["t"] for row in self.rows if row]
        return dict(run=index, line=self.line, case=self.case, rows=len(self.rows),
                    first_s=times[0] if times else None, last_s=times[-1] if times else None)


# The validity bounds and display conversions come from flight_data.lua and
# flight_reference.lua. A valid numeric zero is different from a missing sensor.
CHANNELS = {
    "left": (
        ("ias_ms", "ias_kt", 0, 2000, 1.943844492),
        ("alt_m", "baro_ft", -2000, 50000, 3.280839895),
        ("rpm", "rpm_pct", 0, 120, 1),
        ("fuel", "fuel_kg", 0, 99999, 1),
    ),
    "right": (
        ("vertical_ms", "vs_fpm", -1000, 1000, 196.8503937),
        ("pitch_rad", "pitch_deg", -math.pi, math.pi, 180 / math.pi),
        ("bank_rad", "bank_deg", -math.pi, math.pi, 180 / math.pi),
        ("radar_m", "radar_ft", 0, 50000, 3.280839895),
        ("mag_rad", "mag_deg", -1000, 1000, 180 / math.pi),
    ),
}


@dataclass
class Log:
    runs: list = field(default_factory=list)
    version: str = None
    panel: dict = field(default_factory=dict)
    orphan: bool = False
    ambiguous_panel: bool = False
    synthetic: bool = False

    def add_panel(self, side, payload):
        data = fields(payload)
        tick = number(data.get("tick"))
        samples = self.panel.setdefault(side, {})
        if tick not in TICKS[side] or tick <= max(samples, default=0):
            self.ambiguous_panel = True
            return
        sample = {}
        for key, name, low, high, scale in CHANNELS[side]:
            value = number(data.get(key), low, high)
            sample[name] = None if value is None else value * scale
        if side == "left":
            code = number(data.get("gear"))
            sample["gear"] = GEAR[int(code)] if code in range(4) else "unknown"
        elif sample["mag_deg"] is not None:
            sample["mag_deg"] %= 360
        samples[int(tick)] = sample

    def cockpit(self, issues):
        # A cockpit may log before the mission script starts. The device ticks
        # include no run identifier, so never splice them at observer markers.
        if len(self.runs) != 1 or self.orphan or self.ambiguous_panel:
            issues.add("Cockpit attribution ambiguous. Use one fresh launch per log.")
            return {}
        for side, ticks in TICKS.items():
            samples = self.panel.get(side, {})
            missing = [str(n) for n in ticks if n not in samples]
            if missing:
                issues.add(f"Missing {side} cockpit ticks: " + ", ".join(missing) + ".")
            for tick, sample in samples.items():
                invalid = [name for name, value in sample.items() if value in (None, "unknown")]
                if invalid:
                    issues.add(f"Missing {side} tick {tick} readings: " + ", ".join(invalid) + ".")
        return self.panel


def scan(lines):
    log = Log()
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("SYNTHETIC LOG - NO DCS EXECUTION."):
            log.synthetic = True
        if "DCS/" in line:
            version = VERSION.match(line.strip())
            if version:
                if log.version or log.runs or log.panel or log.orphan:
                    raise LogError("Multiple or late DCS launch headers. Use one original log per launch.")
                log.version = version[1]
        if "TEJAS_V80_" not in line:
            continue
        line = line.strip()
        obs = OBS.match(line)
        if obs:
            marker = SCENARIO.fullmatch(obs[1])
            if not marker:
                raise LogError("Damaged or unknown observer marker. Check the original R3 log.")
            case, payload = marker.groups()
            if payload == "start":
                log.runs.append(Run(case, n))
            elif log.runs:
                log.runs[-1].add(case, payload)
            else:
                log.orphan = True
            continue
        panel = PANEL.match(line)
        if panel:
            log.add_panel(*panel.groups())
    if not log.runs:
        raise LogError("No R3 observer start marker. Check the saved log, mission and build.")
    return log


def read(path):
    try:
        if not path.is_file():
            raise LogError("Expected a saved log file.")
        with path.open("rb") as raw:
            utf16 = raw.read(2) in (b"\xff\xfe", b"\xfe\xff")
        with path.open(encoding="utf-16" if utf16 else "utf-8-sig", errors="replace") as lines:
            return scan(lines)
    except (OSError, UnicodeError):
        raise LogError("Cannot read the saved log. Check the path and file access.") from None


def circuit_samples(rows, occupied, gaps, issues):
    """First observations in one uninterrupted ground / air / ground sequence."""
    if (not occupied or len(rows) != len(occupied) or gaps or occupied[0]["t"] > 0.25
            or occupied[0]["air"] is not False or any(r["air"] is None for r in occupied)):
        issues.add("Circuit sequence withheld. Need continuous occupied samples from runway start.")
        return None
    phases = [list(group) for _, group in groupby(occupied, key=lambda r: r["air"])]
    if len(phases) > 3:
        issues.add("Circuit sequence withheld. Review extra air/ground transitions individually.")
        return None
    before, flying, after = (phases + [[], []])[:3]

    def first(rows, key, test, since=None):
        return next((r["t"] for r in rows if (since is None or r["t"] > since)
                     and r[key] is not None and test(r[key])), None)

    stationary = before[0]["t"] if before[0]["ground_mps"] == 0 else None
    up = first(flying, "gear", lambda g: g == "up")
    # Movement after the first recorded zero could be a later taxi, never
    # substitute it for the missing landing roll.
    rollout = first(after, "ground_mps", lambda v: v > 0)
    stop = first(after, "ground_mps", lambda v: v == 0)
    if rollout is None or (stop is not None and rollout > stop):
        rollout = stop = None
    evidence = dict(
        initial_zero=stationary,
        moving_before=first(before, "ground_mps", lambda v: v > 0, stationary),
        airborne=flying[0]["t"] if flying else None,
        gear_up_in_air=up,
        gear_down_in_air=first(flying, "gear", lambda g: g == "down", up) if up is not None else None,
        ground_again=after[0]["t"] if after else None,
        moving_after=rollout,
        zero_after_roll=stop,
    )
    missing = [name for name, t in evidence.items() if t is None]
    if missing:
        issues.add("Missing runway circuit observations: " + ", ".join(missing) + ".")
    return evidence


def summarize(log, mission, index=None, circuit=False, trace=False):
    """Describe recorded evidence. Never assign a flight pass or a real event time."""
    if index is None:
        if len(log.runs) != 1:
            raise LogError("Multiple observer starts. Use --list and select the run explicitly.")
        index = 1
    if not 1 <= index <= len(log.runs):
        raise LogError("Run number is outside the list of observer starts.")
    run = log.runs[index - 1]
    if run.case != CASES[mission]:
        raise LogError("Mission declaration conflicts with the selected observer case.")

    result = run.identity(index)
    result["synthetic"] = log.synthetic
    if trace:
        result["trace"] = []
    issues = run.issues.copy()
    if log.orphan:
        issues.add("Unassigned observer rows before the first start.")
    if not log.version:
        issues.add("DCS launch header missing. Verify the version manually.")
    result["dcs"] = log.version
    result["cockpit"] = log.cockpit(issues)
    events, states, occupied = [], [], []
    gaps = []
    missing = Counter()
    previous = last_time = None
    after_contact = False
    for row in run.rows:
        if row is None:
            previous = None
            continue
        t = row["t"]
        if last_time is not None:
            if t <= last_time:
                raise LogError("Observer time repeats or goes backwards. Recover an unmixed run.")
            # poll() requests 0.2 s steps until t >= 20, then 1 s. A delay
            # of over half a step is a local review rule, never a DCS limit.
            if t - last_time > (0.30 if last_time < 20 else 1.5) + 1e-6:
                gaps.append([last_time, t])
                previous = None
        last_time = t
        if "air" not in row:
            previous = None
            continue
        occupied.append(row)
        if trace:
            # Show only occupied samples. Never draw through a gap or interpret
            # a missing reading as a zero. Only whitelisted numbers leave here.
            point = {key: row[key] for key in ("t", "air", "world_alt_m", "ground_mps",
                                               "climb_mps", "life", *SURFACES)}
            point.update(zip(LEGS, row["legs"]))
            point["break_before"] = (previous is None or previous["air"] is None or row["air"] is None)
            result["trace"].append(point)
        missing.update(k for k, v in row.items() if v in (None, "unknown"))
        if previous is None:
            after_contact = False
        elif row["air"] is not None and previous["air"] is not None:
            if previous["air"] != row["air"]:
                after_contact = not row["air"]
                events.append(dict(kind="contact" if after_contact else "airborne",
                                   from_s=previous["t"], to_s=t, gear=row["gear"],
                                   legs=row["legs"], ground_mps=row["ground_mps"]))
                if after_contact and row["gear"] == "unknown":
                    issues.add("Incomplete gear evidence at the first ground sample after flight.")
                elif after_contact and row["gear"] != "down":
                    issues.add("Visible gear was not fully down at the first ground sample after flight.")
        else:
            after_contact = False
        if after_contact and row["ground_mps"] == 0:
            events.append(dict(kind="ground_zero", from_s=t, to_s=t, gear=row["gear"],
                               legs=row["legs"], ground_mps=row["ground_mps"]))
            after_contact = False
        if previous is None or row["gear"] != previous["gear"]:
            states.append(dict(t_s=t, gear=row["gear"]))
        previous = row

    early = next((r for r in occupied if r["t"] <= 0.25 and r["world_alt_m"] is not None), None)
    result["start_world_alt_m"] = early["world_alt_m"] if early else None
    result["start_alt_s"] = early["t"] if early else None
    result["check_air_start"] = False
    if mission in AIR_STARTS_M:
        if not early:
            result["check_air_start"] = True
            issues.add("No early world altitude to check the airborne mission.")
        elif round(abs(early["world_alt_m"] - AIR_STARTS_M[mission]), 4) >= AIR_START_SEPARATION_M / 2:
            result["check_air_start"] = True
            issues.add("Initial world altitude far from the declared air start. Check the mission file.")
    if not occupied:
        issues.add("No occupied TejasV80 samples.")
    elif occupied[0]["t"] > 0.25:
        issues.add("First occupied sample is late. Initial state uncertain.")
    else:
        if occupied[0]["air"] is not None and occupied[0]["air"] != (mission != "runway"):
            issues.add("First airborne flag differs from the declared start.")
        if occupied[0]["gear"] == "unknown":
            issues.add("Initial gear evidence is incomplete.")
        elif occupied[0]["gear"] != ("down" if mission == "runway" else "up"):
            issues.add("First visible gear state differs from the declared start.")
    raised = next((r for r in occupied if r["air"] is False and r["gear"] in ("up", "transit")), None)
    if raised:
        issues.add(f'Visible gear not fully down on ground at {raised["t"]:.4f} s. Review ground travel.')
    if gaps:
        issues.add("Observer cadence gap. Review the missing interval.")
    if len(occupied) == 1:
        issues.add("Only one occupied sample. No time history.")
    if missing:
        issues.add("Some occupied readings are missing or invalid.")
    if circuit:
        result["circuit_samples_s"] = circuit_samples(run.rows, occupied, gaps, issues)
    life = [row["life"] for row in occupied if row["life"] is not None]
    if 0 in life:
        issues.add("Reported life reached zero.")
    if any(b < a for a, b in zip(life, life[1:])):
        issues.add("Reported life decreased. Review the flight and contact evidence.")
    result["in_air"] = {}
    for key in ("world_alt_m", "ground_mps", "climb_mps"):
        observed = [r for r in occupied if r["air"] and r[key] is not None]
        if observed:
            low, high = (func(observed, key=lambda r: r[key]) for func in (min, max))
            result["in_air"][key] = dict(low=low[key], low_s=low["t"], high=high[key], high_s=high["t"])
    spans = {}
    for arg in SURFACES:
        samples = [row[arg] for row in occupied if row[arg] is not None]
        spans[arg] = [min(samples), max(samples)] if samples else None
    for inner, outer in (("a11", "a15"), ("a12", "a16")):
        if any(r[inner] != r[outer] for r in occupied if None not in (r[inner], r[outer])):
            issues.add(f"Paired visual arguments {inner}/{outer} differ. Check the mapping.")

    result.update(occupied=len(occupied), gaps=len(gaps), gap_windows_s=gaps, missing=dict(missing),
                  air_samples=sum(row["air"] is True for row in occupied),
                  ground_samples=sum(row["air"] is False for row in occupied),
                  first=occupied[0] if occupied else None, last=occupied[-1] if occupied else None,
                  min_life=min(life, default=None), surfaces=spans, gear_changes=states,
                  events=events, issues=sorted(issues))
    return result
