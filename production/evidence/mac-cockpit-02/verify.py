"""Check the local Phase 2 evidence in place, without unpacking or executing it."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
START = datetime.fromisoformat("2026-12-26T06:13:34+00:00")
SOURCE = ("production/flight/testbench/", "production/flight/module/")


def require(ok, what):
    if not ok:
        raise ValueError(what)


def result(path):
    checks = json.loads(path.read_bytes())
    require(checks["scope"] == "offline" and checks["passed"] is True, path)
    rows = checks["checks"]
    for check in rows:
        require(check["status"] == "PASS" or
                (check["name"] == "LuaJIT" and check["status"] == "SKIP"), check)
    require(any(row["name"] == "Action inventory" for row in rows), path)
    return sum(row["status"] == "PASS" for row in rows)


def archive(label, hour):
    folder = HERE / label
    meta = json.loads((folder / "snapshot.json").read_bytes())
    require(meta["checkpoint"] == label and meta["check_exit"] == 0, label)
    delta = (datetime.fromisoformat(meta["utc"]) - START).total_seconds()
    require(abs(delta - 3600 * hour) < (60 if not hour else 2), label + " timestamp")
    files = meta["files"]
    with ZipFile(folder / "sources.zip") as saved:
        require(sorted(saved.namelist()) == sorted(files), label + " file list")
        for name, expected in files.items():
            require(name.startswith(SOURCE) and ".." not in Path(name).parts, name)
            require(sha256(saved.read(name)).hexdigest() == expected, label + " " + name)
    passed = result(folder / "checks.json")
    print(label, meta["utc"], len(files), "files verified,", passed, "offline passes")
    return files


def run(through, current):
    initial = archive("00-baseline", 0)
    def module(entries):
        return {p: h for p, h in entries.items() if p.startswith(SOURCE[1])}
    cycles = sweeps = 0
    for hour in range(2, through + 1, 2):
        label = f"{hour:02d}h"
        files = archive(label, hour)
        require(module(files) == module(initial), label + " changed module")
        review = HERE / ("review-" + label)
        require(result(review / "dual-checks.json") >= 16, label + " dual runtime checks")
        logs = [json.loads(line) for line in (review / "browser.jsonl").read_text().splitlines()]
        end = logs[-1]
        require(logs[0]["status"] == "started" and end["status"] == "passed", label + " browser")
        require(end["cycles"] == len(logs) - 2 and end["sweeps"] == end["minutes"], label)
        for i, row in enumerate(logs[1:-1], 1):
            require(row["status"] == "cycle" and row["cycles"] == i, label + " sequence")
        if hour >= 4:
            require(end["framesChecked"] == 673 * end["cycles"], label + " frame count")
        if hour >= 6:
            require(end["faults"], label + " missing power fault exercise")
        if hour == 8:
            require(end["integrated"], label + " missing integration test")
            require(result(review / "checkout-checks.json") >= 16, "clean checkout results")
            extra = json.loads((review / "checkout-luajit.jsonl").read_text().splitlines()[-1])
            require(extra["status"] == "passed" and extra["runtime"] == "luajit", "checkout endurance")
        cycles += end["cycles"]
        sweeps += end["sweeps"]
    for runtime in ("lua", "luajit"):
        log = HERE / "review-02h" / (runtime + ".jsonl")
        last = json.loads(log.read_text().splitlines()[-1])
        require(last["status"] == "passed" and last["panel"] and last["runtime"] == runtime, log)
    if current:
        live = {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
                for name in SOURCE for p in (ROOT / name).rglob("*")
                if p.is_file() and p.name != ".DS_Store"}
        require(live == files, "Working files differ from the selected checkpoint")
        print("Current bench and module match", label)
    print("PASS", sweeps, "browser sweeps and", cycles, "full playbacks recorded")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, choices=(2, 4, 6, 8), default=8)
    parser.add_argument("--current", action="store_true", help="compare active sources to last snapshot")
    args = parser.parse_args()
    run(args.through, args.current)
