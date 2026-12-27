"""Cross-check the saved preview observations without opening Blender."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def read(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def require(value, message):
    if not value:
        raise ValueError(message)


source = read("../mk1-exterior/log/V80")["saved"]
require(hashlib.sha256((ROOT / "Tejas-Mk1.blend").read_bytes()).hexdigest() == source, "V80 master")
bench = read("bench")
require(bench["passed"] and sum(row["status"] == "PASS" for row in bench["checks"]) >= 28, "bench")
rig = read("verification")
require(rig["passed"] and rig["source"] == source and len(rig["poseDeltas"]) == 34, "pose coverage")
require(len(rig["maxMatrixErrors"]) == 19 and max(rig["maxMatrixErrors"].values()) < 1e-5, "source poses")
motion = read("scrub")
require(motion["passed"] and motion["samples"] == 193 and motion["returnComparisons"] >= 14976,
        "movement sampling")
require(max(motion["maxFixedError"], motion["maxReturnError"]) < 1e-5, "return checks")
require(len(list((HERE / "views").glob("*.jpg"))) == 46 and (HERE / "motion.mp4").stat().st_size > 0,
        "presentation files")


def compare(name, runs, window=False):
    result = read(name)
    require(result["source"] == source and result["passed"] and result["runs"] == runs, name)
    require(result["background"] != window, name)
    if window:
        require(len(result["checks"]) == 4 and all(s.startswith("PASS ") for s in result["checks"]), name)
    cases = {s["name"]: (s["state"], s["lamp"], s["matrices"]) for s in result["samples"]}
    require(len(cases) == 15 and cases["neutral"] == cases["reset"], name)
    return cases


visible = compare("interactive", 1, True)
for report, count in [("repeat-initial", 1600), ("repeat-final", 1200)]:
    require(visible == compare(report, count), report + " differs from visible session")
print("PASS V80 identity, saved pose and motion tests, visible session and both repeat runs")
