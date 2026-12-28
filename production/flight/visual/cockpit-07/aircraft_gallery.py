"""Publish matched, lossless whole-aircraft comparisons. Verify without local .blend derivatives."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

import assemble

ROOT = assemble.ROOT
LOCAL = ROOT / ".research/phase7"
PUBLIC = assemble.PILOT.parent
DEST = PUBLIC / "aircraft/frames"
SCRIPT = Path(__file__).with_name("whole_views.py")
PREFIX = "window.TEJAS_AIRCRAFT = "
JOBS = {"parked": 1, "raised": 73, "sill": 73, "doors": 289, "clean": 337, "brakes": 601}
VERSIONS = ("saved", "source", "controls")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def check(view, shots, report):
    """The independently rendered copies must use the same view and light recipe."""
    require(set(shots) == set(VERSIONS), "Missing revision")
    scene = shots["saved"]["settings"]
    stamp = sha256(json.dumps(scene, sort_keys=True).encode()).hexdigest()
    for key in VERSIONS:
        shot = shots[key]
        expected = report["aircraft"] if key == "saved" else assemble.V80
        require(shot["model"] == expected and shot["source"] == assemble.V80, "Wrong input")
        require(shot["revision"] == key and shot["recipe"] == stamp and shot["settings"] == scene,
                f"Settings differ in {view} {key}")
        require(0 < shot["elapsed"] and math.isfinite(shot["elapsed"]), "Bad duration")
        require(re.fullmatch("[0-9a-f]{64}", shot["sha256"]), "Bad render checksum")
    require(scene["sourceScript"] == assemble.checksum(SCRIPT), "Render script changed")
    require(scene["view"] == view and scene["frame"] == scene["pose"][0] == JOBS[view], "Wrong view or pose")
    require(scene["paired"] == scene["pose"][-1] == (view == "doors"), "Wrong tank option")
    require(scene["floor"][0] == (view in {"doors", "clean"}), "Wrong presentation floor")
    require(scene["size"] == [1920, 1080] and scene["blender"] == report["blender"]
            and (scene["renderer"], scene["device"], scene["samples"], scene["seed"], scene["lens"]) ==
            ("CYCLES", "CPU", 64, 45, 70) and len(scene["lights"]) == 12, "Unexpected capture settings")
    return scene


def pixels(file, kind):
    with Image.open(file, formats=[kind]) as image:
        require(image.size == (1920, 1080) and image.mode == "RGB", "Expected full-size 8-bit RGB")
        if kind == "WEBP":
            require(image.n_frames == 1 and not image.info.keys() & {"icc_profile", "exif", "xmp"},
                    "Unexpected metadata or animation")
        data = np.array(image)
    require(data.std() > 4, "Empty render")
    return data


def metrics(data):
    out = {}
    for key in ("source", "controls"):
        d = np.abs(data["saved"].astype(np.int16) - data[key])
        out[key] = dict(maxChange=int(d.max()), differentPixels=int(np.count_nonzero(d.max(axis=2))),
                        meanChange=float(d.mean()))
    return out


def collect(view, tag, report, stage=None):
    paths, shots = {}, {}
    for key in VERSIONS:
        base = LOCAL / (tag + "-" + key) / view
        require(base.resolve() == base, "Expected local captures")
        paths[key] = base.with_suffix(".png")
        shots[key] = json.loads(base.with_suffix(".json").read_text(encoding="utf-8"))
    check(view, shots, report)
    gallery, rgb, compressed = {}, {}, {}
    for key, path in paths.items():
        require(path.resolve() == path and shots[key]["sha256"] == assemble.checksum(path), "Changed image")
        data = rgb[key] = pixels(path, "PNG")
        if stage:
            digest = sha256(data).hexdigest()
            if digest not in compressed:
                file = stage / f"{view}.{key}.webp"
                with file.open("xb") as writer:
                    Image.fromarray(data).save(writer, format="WEBP", lossless=True, method=3)
                require(np.array_equal(pixels(file, "WEBP"), data), "Compressed pixels differ")
                compressed[digest] = dict(file=file.name, rgb=digest, sha256=assemble.checksum(file))
            gallery[key] = compressed[digest]
    result = metrics(rgb)
    print(view, result, flush=True)
    return dict(shots=shots, gallery=gallery, metrics=result)


def verify(folder, report):
    data = (folder/"data.js").read_text(encoding="utf-8")
    require(data.startswith(PREFIX) and data.endswith(";\n"), "Invalid records")
    records = json.loads(data[len(PREFIX):-2])
    require(list(records) == list(JOBS), "Incomplete comparison set")
    files = {"data.js"}
    for view, entry in records.items():
        check(view, entry["shots"], report)
        decoded = {}
        for key in VERSIONS:
            item = entry["gallery"][key]
            require(item["file"] in {view + "." + v + ".webp" for v in VERSIONS}, "Unexpected path")
            file = folder/item["file"]
            require(file.resolve() == file and assemble.checksum(file) == item["sha256"], "WebP changed")
            decoded[key] = pixels(file, "WEBP")
            require(sha256(decoded[key]).hexdigest() == item["rgb"], "Lossless RGB differs")
            files.add(file.name)
        require(metrics(decoded) == entry["metrics"], "Pixel counts differ")
    require({f.name for f in folder.iterdir()} == files, "Unexpected files")
    print("Verified", len(records), "matched views,", len(files)-1, "distinct RGB files")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--publish", metavar="TAG", help="Create an evidence set once")
    mode.add_argument("--inspect", metavar="TAG", help="Check original local renders")
    args = cli.parse_args()
    assemble.inputs()
    public = json.loads((PUBLIC/"assembly.json").read_text(encoding="utf-8"))["build"]
    require(public["master"] == assemble.V80 and public["approval"] == assemble.APPROVAL
            and public["recipe"] == assemble.RECIPE and public["installed"]["cockpit"] == assemble.approved_cockpit(),
            "Approval record changed")
    tag = args.publish or args.inspect
    if tag is None:
        return verify(DEST, public)
    require(re.fullmatch("[a-zA-Z0-9_-]+", tag), "Use a local tag")
    report = assemble.check_saved(assemble.OUTPUT)
    if args.inspect:
        for job in JOBS:
            collect(job, tag, report)
        return
    require(public == report, "Record the reviewed build before publishing")
    require(DEST.resolve() == DEST and not DEST.exists() and not DEST.is_symlink(), "Keep existing evidence")
    DEST.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=DEST.parent) as tmp:
        stage = Path(tmp)/"frames"
        stage.mkdir()
        records = {v: collect(v, tag, report, stage) for v in JOBS}
        text = PREFIX + json.dumps(records, indent=1, allow_nan=False) + ";\n"
        (stage/"data.js").write_bytes(text.encode("utf-8"))
        verify(stage, report)
        require(not DEST.exists(), "Destination exists")
        stage.rename(DEST)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError) as error:
        sys.exit(f"Comparison stopped: {error}")
