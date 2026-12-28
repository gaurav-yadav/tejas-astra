"""Compare the Mac exterior trials. Package lossless RGB only, never workstation metadata."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import tempfile

import numpy as np
from PIL import Image

import distance_compare
from plan import VIEWS, region

HERE = Path(__file__).resolve().parent
VISUAL = HERE.parents[1]
ROOT = VISUAL.parents[2]
LOCAL = ROOT / ".research/phase7"
EVIDENCE = ROOT / "production/evidence"
DEST = EVIDENCE / "mac-distance-07/frames"
LEDGER = EVIDENCE / "cockpit-07/distance.json"
SCRIPTS = ("cockpit-07/distance_render.py", "cockpit-07/shared.py", "cockpit-07/distant.py",
           "cockpit-07/distance/plan.py", "cockpit-07/contact.py", "cockpit-06/daylight.py",
           "cockpit-06/wear.py", "cockpit-06/accents.py", "cockpit-06/finishes.py",
           "cockpit-06/cabin.py", "hardware-h01/hardware.py", "hardware-h01/surface.py")
POSE = {"closed": 1, "open": 73}
SEEDS = {"Full": 45, "Repeat": 139, "Reduced": 45}
JOBS = [name + "." + pose for name in VIEWS for pose in POSE]
FORMAT = "window.TEJAS_DISTANCE = "
SAMPLE = ([1920, 1080], 96)


def require(test, reason):
    if not test:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    original = read(LEDGER)
    require(original["source"] == "09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd"
            == sha(ROOT / "Tejas-Mk1.blend"), "Expected V80")
    return original, {name: sha(VISUAL / name) for name in SCRIPTS}


def check(job, rows, audit, original, scripts, sample=SAMPLE):
    """Check the three sidecars and restoration evidence before looking at pixels."""
    require(job in JOBS and rows.keys() == SEEDS.keys(), "Expected a complete camera triplet")
    view, pose = job.split(".")
    base = rows["Full"]
    size, samples = sample
    require(base["job"] == job and base["frame"] == POSE[pose], "Wrong pose or view")
    require(base["source"] == original["source"] and base["scripts"] == scripts
            and base["look"] == "controls", "Wrong source or appearance scripts")
    require((base["size"], base["samples"]) == sample and base["engine"] == "CYCLES"
            and base["device"] == "CPU" and base["blender"] == original["blender"], "Wrong render setup")
    camera = VIEWS[view]
    # The plans come from pure Python, with possible libm rounding across hosts.
    for key, expected in camera.items():
        vals = expected if isinstance(expected, tuple) else [expected]
        got = base["camera"][key]
        got = got if isinstance(got, list) else [got]
        require(len(got) == len(vals) and all(math.isclose(a, b, rel_tol=0, abs_tol=1e-10)
                for a, b in zip(got, vals)), "Camera differs from plan")
    require(list(region(camera, *size)) == base["region"], "Canopy estimate differs from plan")
    x, y, right, bottom = base["region"]
    left, top, r, b = base["detailBounds"]
    require(0 <= x <= left < r <= right <= size[0] and 0 <= y <= top < b <= bottom <= size[1]
            and all(type(n) is int for n in base["detailBounds"]), "Detail projection out of bounds")
    varying = {"revision", "sha256", "elapsed", "seed"}
    require(re.fullmatch("[0-9a-f]{64}", base["recipe"]), "Invalid recipe")
    for key, row in rows.items():
        require(row.keys() == base.keys() and all(row[k] == base[k] for k in base.keys() - varying),
                "Mismatched render settings")
        require(row["revision"] == key and row["seed"] == SEEDS[key], "Wrong variant or seed")
        require(math.isfinite(row["elapsed"]) and row["elapsed"] > 0, "Invalid render duration")
        require(re.fullmatch("[0-9a-f]{64}", row["sha256"]), "Invalid PNG digest")
    # The light and the camera are the only two new objects.
    require(audit["frame"] == base["frame"] and audit["otherObjects"] == original["otherObjects"] + 2,
            "Unexpected trial pose or scope")
    require(audit["restored"] is True and audit["after"] == audit["before"], "Did not restore scene")
    require(audit.keys() == original.keys() and all(audit[k] == original[k]
            for k in audit.keys() - {"frame", "otherObjects", "animationSHA256"}), "Different hidden set")
    require(re.fullmatch("[0-9a-f]{64}", audit["animationSHA256"]) and
            (pose == "closed") == (audit["animationSHA256"] == original["animationSHA256"]),
            "Unexpected pose signature")


def same_trials(records):
    require(list(records) == JOBS, "Incomplete report")
    for pose in POSE:
        signatures = {entry["audit"]["animationSHA256"] for job, entry in records.items()
                      if job.endswith("." + pose)}
        require(len(signatures) == 1, "Animation differs between matched camera positions")
    for view in VIEWS:
        a, b = [records[view + "." + pose]["rows"]["Full"] for pose in POSE]
        require(a["detailBounds"] == b["detailBounds"], "Panel moved between poses")


def pixels(frames, base):
    require(all([a.shape[1], a.shape[0]] == base["size"] for a in frames), "Unexpected pixel dimensions")
    wide = distance_compare.measure(*frames, base["region"])
    require(not wide["identicalControls"], "Repeat needs a distinct noise sample")
    return dict(panel=distance_compare.measure(*frames, base["detailBounds"])["canopy"],
                canopy=wide["canopy"], outside=wide["rest"])


def label(job, entry):
    a = entry["metrics"]["panel"]
    print(job, entry["rows"]["Full"]["detailBounds"], "peak", a["maximum"], "repeat p99",
          a["noiseP99"], "above both", a["aboveNoise"], "3x3", a["coherent3x3"]["aboveNoise"],
          flush=True)


def fetch(tag, job, original, scripts, dest=None, sample=SAMPLE):
    require(re.fullmatch("[A-Za-z0-9_-]+", tag) and job in JOBS, "Unexpected tag or job")
    paths = {name: LOCAL / (tag + name) / job for name in SEEDS}
    require(all(f == f.resolve() for f in paths.values()), "Use local files")
    rows = {name: read(Path(str(f) + ".json")) for name, f in paths.items()}
    audit = read(Path(str(paths["Reduced"]) + ".audit.json"))
    check(job, rows, audit, original, scripts, sample)
    arrays, gallery = [], {}
    for name, f in paths.items():
        img, h = distance_compare._read(Path(str(f) + ".png"))
        require(h == rows[name]["sha256"], "PNG changed since rendering")
        arrays.append(img)
        if dest:
            file = dest / (job + "." + name + ".webp")
            with file.open("xb") as stream:
                Image.fromarray(img).save(stream, format="WEBP", lossless=True, method=3)
            with Image.open(file) as proof:
                require(np.array_equal(img, np.asarray(proof)), "RGB changed in packaging")
            gallery[name] = dict(file=file.name, sha256=sha(file), rgb=hashlib.sha256(img).hexdigest())
    entry = dict(rows=rows, audit=audit, gallery=gallery, metrics=pixels(arrays, rows["Full"]))
    label(job, entry)
    return entry


def publish(tag):
    original, scripts = inputs()
    require(not DEST.exists() and DEST.resolve() == DEST and not DEST.is_symlink(),
            "Keep published frames intact. Use a fresh destination in a separate checkout.")
    DEST.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as tmp:
        stage = Path(tmp) / "frames"
        stage.mkdir()
        records = {k: fetch(tag, k, original, scripts, stage) for k in JOBS}
        same_trials(records)
        # A local script allows the comparison to open offline via file://.
        text = FORMAT + json.dumps(records, indent=1, allow_nan=False) + ";\n"
        (stage / "data.js").write_text(text, encoding="utf-8", newline="\n")
        require(not DEST.exists(), "Destination exists")
        stage.rename(DEST)


def verify(dest=DEST):
    original, scripts = inputs()
    payload = (dest / "data.js").read_text(encoding="utf-8")
    require(payload.startswith(FORMAT) and payload.endswith(";\n"), "Malformed evidence")
    records = json.loads(payload[len(FORMAT):-2])
    same_trials(records)
    expected = {"data.js"}
    for job, entry in records.items():
        check(job, entry["rows"], entry["audit"], original, scripts)
        arrays = []
        for variant in SEEDS:
            data = entry["gallery"][variant]
            name = job + "." + variant + ".webp"
            file = dest / name
            require(name == data["file"] and file.resolve() == file and sha(file) == data["sha256"],
                    "Gallery file mismatch")
            expected.add(name)
            with Image.open(file, formats=["WEBP"]) as image:
                require(image.mode == "RGB" and image.n_frames == 1 and not image.info.keys() &
                        {"exif", "icc_profile", "xmp"}, "Unexpected image metadata or mode")
                rgb = np.array(image)
            require(hashlib.sha256(rgb).hexdigest() == data["rgb"], "Pixels differ from the source PNG")
            arrays.append(rgb)
        require(pixels(arrays, entry["rows"]["Full"]) == entry["metrics"], "Measurements changed")
        label(job, entry)
    require({f.name for f in dest.iterdir()} == expected, "Unexpected files in the gallery")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--publish", metavar="TAG", help="Package all 36 original renders once")
    mode.add_argument("--inspect", metavar="TAG", help="Check selected raw triplets")
    cli.add_argument("jobs", nargs="*")
    args = cli.parse_args()
    try:
        if args.inspect:
            refs, sources = inputs()
            for key in args.jobs or JOBS:
                fetch(args.inspect, key, refs, sources)
        elif args.jobs:
            cli.error("Select raw jobs with --inspect")
        elif args.publish:
            publish(args.publish)
        else:
            verify()
    except (ValueError, KeyError, TypeError, OSError) as problem:
        sys.exit(f"Distance comparison stopped: {problem}")
