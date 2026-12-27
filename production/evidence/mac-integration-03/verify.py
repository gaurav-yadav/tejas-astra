"""Review the timed source archives and their recorded offline results, without extracting code."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
START = datetime.fromisoformat("2026-12-26T17:14:36+00:00")
SOURCE = ("production/flight/module/", "production/flight/testbench/")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def results(path):
    report = json.loads(path.read_bytes())
    require(report["scope"] == "offline" and report["passed"] is True, path)
    tests = report["checks"]
    for case in tests:
        require(case["status"] == "PASS" or
                (case["status"] == "SKIP" and case["name"] == "LuaJIT"), case)
    require(any(t["name"] == "Action inventory" for t in tests), path)
    return sum(t["status"] == "PASS" for t in tests)


LOGS = {
    2: "lua luajit calibration",
    4: "integration bezel",
    6: "lua luajit startup",
    8: "initial replay limit integration limit-retest",
    10: "files lua-luajit luajit-lua",
    12: "integration lua luajit",
}
DUAL = {2: 21, 4: 21, 6: 23, 8: 24, 10: 28, 12: 28}


def check_source(review, files):
    source = json.loads((review / "preflight.json").read_bytes())
    require(source["passed"] and not source["issues"], review)
    require(source["installation"].startswith("BLOCKED") and
            source["simulator"].startswith("UNVERIFIED"), review)
    expected = {path: digest for path, digest in files.items()
                if path.startswith("production/flight/module/Tejas-Mk1/")}
    manifest = {"production/flight/module/" + row["path"]: row["sha256"]
                for row in source["files"]}
    require(manifest == expected and len(manifest) == 9, f"{review} module digest mismatch")


def check_samples(review):
    sample = json.loads((HERE / "review-08h/session.json").read_bytes())
    count, fields = len(sample["frames"]), len(sample["fields"])
    for runtime in ("lua", "luajit"):
        report = json.loads((review / (runtime + "-sample.json")).read_bytes())
        require(report["passed"] and report["lua"] == runtime and report["verified"] == count
                and report["comparisons"] == count * fields, report)


def check(hour):
    name = f"{hour:02d}h" if hour else "00-baseline"
    folder = HERE / name
    meta = json.loads((folder / "snapshot.json").read_text())
    require(meta["checkpoint"] == name and meta["check_exit"] == 0, name)
    delta = (datetime.fromisoformat(meta["utc"]) - START).total_seconds()
    require(abs(delta - hour * 3600) < (60 if not hour else 5), name + " time mismatch")
    files = meta["files"]
    with ZipFile(folder / "sources.zip") as archive:
        require(sorted(archive.namelist()) == sorted(files), name + " inventory mismatch")
        for path, digest in files.items():
            require(path.startswith(SOURCE) and ".." not in Path(path).parts, path)
            require(sha256(archive.read(path)).hexdigest() == digest, name + " " + path)
    count = results(folder / "checks.json")
    print(name, meta["utc"], len(files), "files verified,", count, "offline passes")
    if hour:
        review = HERE / ("review-" + name)
        require(results(review / "dual-checks.json") >= DUAL[hour], name + " dual checks")
        check_source(review, files)
        if hour >= 10:
            check_samples(review)
        if hour == 12:
            recorded = json.loads((HERE / "10h/snapshot.json").read_bytes())
            require(files == recorded["files"], "Clean candidate differs from final source")
            ui = json.loads((review / "clean-ui.json").read_bytes())
            targets = {"test-server.mjs", "--full", "--cockpit", "--lab", "--clicks",
                       "--startup", "--replay", "--files"}
            require({row["cmd"].split()[-1].split("/")[-1] for row in ui} == targets, "UI coverage")
            require(all(row["exit"] == 0 and any(line.startswith("PASS ") for line in row["output"])
                        for row in ui), "UI results")
        for stem in LOGS[hour].split():
            require((review / (stem + ".jsonl")).is_file(), name + " missing " + stem)
        for path in sorted(review.glob("*.jsonl")):
            log = [json.loads(line) for line in path.read_bytes().splitlines()]
            require(log[0]["status"] == "started" and log[-1]["status"] == "passed", path)
            require(all(row["status"] != "failed" for row in log), path)
            print(" ", path.name, len(log), "records, completed")
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, choices=range(0, 13, 2), default=12)
    parser.add_argument("--current", action="store_true", help="compare the final selected snapshot to disk")
    args = parser.parse_args()
    for h in range(0, args.through + 1, 2):
        expected = check(h)
    if args.current:
        current = {f.relative_to(ROOT).as_posix(): sha256(f.read_bytes()).hexdigest()
                   for base in SOURCE for f in (ROOT / base).rglob("*")
                   if f.is_file() and f.name != ".DS_Store"}
        require(current == expected, "Working files differ from the selected checkpoint")
        print("Active module and bench match.")
