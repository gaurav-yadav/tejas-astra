"""Read-only production status and evidence checks for the Tejas exterior."""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = {"side", "opposite", "top", "front", "rear", "quarter"}
PAIRED = {"wings", "cheeks", "maingear", "doors"}
VIEWS = [
    BASE | {"parked_" + view for view in BASE},
    BASE | {"underside", "grazing", "parked"},
    {"close", "reduced", "clay", "wire"},
    {"start", "quarter", "middle", "three_quarters", "end"},
    {"daylight", "shade", "side", "opposite", "glass", "parked"},
    {"viewer", "simulator", "reload", "lod"},
    {"before", "after"},
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def proof(directory, filename, extensions):
    require(isinstance(filename, str) and Path(filename).name == filename,
            "Evidence must be a filename in the revision directory")
    path = directory / filename
    require(path.suffix.lower() in extensions and not path.is_symlink()
            and path.is_file() and path.stat().st_size, f"Missing or invalid evidence: {path}")


def check(data):
    phase = data["phase"]
    require(phase in ("setup", "production"), "Invalid phase")
    components = {}
    for row in data["components"]:
        name = row["id"]
        require(name and name not in components and row["refs"] and row["label"],
                f"Duplicate or incomplete component: {name}")
        require(type(row["from"]) is int and 1 <= row["from"] <= 7,
                f"Invalid starting pass: {name}")
        components[name] = row["from"]
    require(PAIRED <= {name for name, start in components.items() if start == 1},
            "Missing bilateral blockout scope")
    work, reviews = data["work"], data["reviews"]
    require(isinstance(work, dict) and isinstance(reviews, list) and len(reviews) <= 7,
            "Invalid work or review records")
    require(phase == "production" or not (reviews or work), "Setup cannot claim scene work")
    revisions = set()
    for number, review in enumerate(reviews, start=1):
        require(review["pass"] == number and review["verdict"] == "PASS",
                f"Expected accepted P{number} in sequence")
        revision = review["revision"]
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", revision)
                and revision not in revisions, f"Invalid or reused revision: {revision}")
        revisions.add(revision)
        author = review["author"].strip().casefold()
        reviewer = review["reviewer"].strip().casefold()
        require(author and reviewer and author != reviewer, f"P{number} requires independent QA")
        due = sorted(name for name, start in components.items() if start <= number)
        require(sorted(review["ids"]) == due, f"P{number} component coverage mismatch")
        for side in ("left", "right"):
            require(PAIRED <= set(review["sides"][side]), f"P{number} incomplete {side} checks")
        folder = ROOT / "evidence" / revision
        require(folder.resolve() == folder, "Evidence directory cannot use symlinks")
        proof(folder, review["report"], {".md"})
        captures = review["captures"]
        require(isinstance(captures, dict), "Captures must map view names to filenames")
        missing = VIEWS[number - 1].difference(captures)
        require(not missing, f"P{number} missing views: {sorted(missing)}")
        require(len(set(captures.values())) == len(captures), "Use distinct capture filenames")
        for filename in captures.values():
            proof(folder, filename, {".jpg", ".jpeg", ".png"})
        if number == 6:
            proof(folder, review["runtime_log"], {".txt", ".log", ".md"})

    active = len(reviews) + 1
    due = {name for name, start in components.items() if start <= active} if active <= 7 else set()
    require(set(work) <= due, f"Out-of-pass IDs: {sorted(set(work) - due)}")
    require(set(work.values()) <= {"started", "blocked", "ready"}, "Invalid work status")
    return active, due


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gate", type=int, choices=range(1, 8), help="Require acceptance through pass N")
    options = parser.parse_args()
    try:
        data = json.loads((ROOT / "COMPONENT_REGISTRY.json").read_text(encoding="utf-8"))
        active, due = check(data)
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as error:
        print(f"Invalid production record: {error}", file=sys.stderr)
        return 2

    print(f"Phase: {data['phase']} | Accepted passes: {active - 1}/7")
    if active <= 7:
        work = data["work"]
        ready = sum(status == "ready" for status in work.values())
        print(f"P{active} coverage: {ready}/{len(due)} ready for review")
        for status in ("blocked", "started", "pending"):
            names = sorted(name for name in due if work.get(name, "pending") == status)
            if names:
                print(status.capitalize() + ": " + ", ".join(names))
        print("Required views: " + ", ".join(sorted(VIEWS[active - 1])))
    if data["phase"] == "setup":
        print("Setup only. No scene authorization.")
    if options.gate:
        passed = active > options.gate
        print(f"P{options.gate}: " + ("PASS on record" if passed else "HOLD"))
        return 0 if passed else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
