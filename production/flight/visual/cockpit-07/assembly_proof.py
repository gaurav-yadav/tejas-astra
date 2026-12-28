"""Check a saved full-aircraft render against the published Phase 7 source PNGs."""
import argparse
import json
import re
import sys

import numpy as np

import assemble
from review import read, dest


def comparison(reference, render, jobs):
    if not re.fullmatch("[a-zA-Z0-9_-]+", render) or reference == render:
        raise ValueError("Choose a separate local capture set")
    assemble.inputs()
    report = assemble.check_saved(assemble.OUTPUT)
    records = {item["job"]: item for item in
               json.loads((dest / reference / "captures.json").read_text(encoding="utf-8"))}
    if not jobs:
        jobs = list(records)
    if not set(jobs) <= records.keys() or len(set(jobs)) != len(jobs):
        raise ValueError("Use unique jobs from the selected recorded set")
    views = []
    for job in jobs:
        before, a = read(reference, job)
        after, b = read(render, job)
        approved = records[job]
        if (approved["revision"] != before["revision"] or before["revision"] != "controls" or
                before["sha256"] != approved["sha256"] or after["revision"] != "assembled" or
                after["study"] != report["aircraft"]):
            raise ValueError(f"Source mismatch for {job}")
        for key in ("source", "blender", "device", "recipe", "job", "engine", "seed", "size", "samples"):
            if approved[key] != before[key] or before[key] != after[key]:
                raise ValueError(f"Inconsistent {key} for {job}")
        delta = np.abs(a - b)
        views.append(dict(job=job, recipe=before["recipe"], size=before["size"], device=before["device"],
                          samples=before["samples"], original=before["sha256"], saved=after["sha256"],
                          differentPixels=int(np.count_nonzero(delta.max(axis=2))),
                          maxChange=int(delta.max()), meanChange=float(delta.mean())))
    return dict(aircraft=report["aircraft"], master=report["master"], approval=report["approval"],
                reference=reference, blender=report["blender"], views=views)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reference", choices=["installed", "controls", "firstLight"])
    cli.add_argument("render", help="New study.py assembled capture folder under .research/phase7")
    cli.add_argument("jobs", nargs="*")
    args = cli.parse_args()
    try:
        data = comparison(args.reference, args.render, args.jobs)
    except (ValueError, OSError, KeyError, AssertionError) as exc:
        cli.error(str(exc) or "Unverified PNG or capture metadata")
    print(json.dumps(data, sort_keys=True, indent=2))
    # A difference asks for inspection. It does not by itself establish a visual defect.
    return int(any(item["differentPixels"] for item in data["views"]))


if __name__ == "__main__":
    sys.exit(main())
