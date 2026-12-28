"""Build the approved Phase 7 look on a complete V80 copy, or verify a prior build."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MASTER = ROOT / "Tejas-Mk1.blend"
OUTPUT = ROOT / "build/Tejas-Mk1-Phase7"
AIRCRAFT = "Tejas-Mk1-Phase7.blend"
REPORT = "verified.json"
V80 = "09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd"
APPROVAL = "6f1636a3dbb1178c903f386054362571816509d8"
RECIPE = "1618066348bf6f696d555c5f51f7a337f110366040db3bc75a593bc1cb986552"
PILOT = ROOT / "production/evidence/cockpit-07/Pilot07.json"
BACKLIGHT_SHA = "104e4fe9f9c8dd9f904b83eb958f2eb830b4f7ca9accd06c8e497b2d9c3d7957"
PILOT_SHA = "853a10acc43f1dea9fde3dbee91148879dbf8f4fdeeb2992c8b1f176e08b70f2"


def checksum(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def recipe():
    """The nine material sources at the approved commit. Line endings follow .gitattributes."""
    h = hashlib.sha256()
    for name in ("cockpit-06/accents.py", "cockpit-06/cabin.py", "cockpit-06/daylight.py",
                 "cockpit-06/finishes.py", "cockpit-06/wear.py", "cockpit-07/contact.py",
                 "cockpit-07/shared.py", "hardware-h01/hardware.py", "hardware-h01/surface.py"):
        path = HERE.parent / name
        h.update(name.encode() + b"\0" + bytes.fromhex(checksum(path)))
    return h.hexdigest()


def inputs():
    if MASTER.resolve() != MASTER or checksum(MASTER) != V80:
        raise ValueError("V80 mismatch. Keep the root file intact.")
    if (recipe() != RECIPE or checksum(PILOT) != PILOT_SHA
            or checksum(HERE.parent / "hardware-h01/backlight.py") != BACKLIGHT_SHA):
        raise ValueError("The selected appearance or pilot record differs from 6f1636a3.")


def executable(override):
    name = override or os.environ.get("TEJAS_BLENDER") or shutil.which("blender")
    if not name and sys.platform == "darwin":
        name = "/Applications/Blender.app/Contents/MacOS/Blender"
    if not name or not Path(name).is_file():
        raise ValueError("Supply --blender with the full path to the installed Blender executable.")
    return Path(name).resolve()


def approved_cockpit():
    pilot = json.loads(PILOT.read_text(encoding="utf-8"))
    poses = hashlib.sha256(json.dumps(pilot["poses"], sort_keys=True).encode()).hexdigest()
    return dict(members=len(pilot["members"]), images=len(pilot["images"]),
                materials=pilot["materialCount"], frames=len(pilot["poses"]),
                pilotLayout=pilot["layout"], transforms=poses, referencePoseMatch=True)


def check_saved(folder):
    model, report = folder / AIRCRAFT, folder / REPORT
    for path in (model, report):
        if path.resolve() != path or path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected a separate {path.name}. Preserve the existing build folder.")
    data = json.loads(report.read_text(encoding="utf-8"))
    if (data["approval"] != APPROVAL or data["master"] != V80 or data["recipe"] != RECIPE
            or data["aircraft"] != checksum(model) or model.samefile(MASTER)
            or data["bytes"] != model.stat().st_size or not data["blender"]
            or data["installed"]["cockpit"] != approved_cockpit()
            or (data["changedMaterials"], data["slotOverrides"], data["materialUsers"]) != (104, 113, 146)
            or tuple(data["preserved"][k] for k in ("objects", "meshes", "actions", "packed"))
            != (775, 515, 32, 108)):
        raise ValueError("Existing output differs from its build record. It will not be overwritten.")
    return data


def local_dir(path):
    if path.resolve() != path or path.is_symlink():
        raise ValueError(f"Use a local directory for {path.name}")


def assemble(blender, verify_only):
    inputs()
    for folder in (ROOT / ".research", ROOT / ".research/phase7", OUTPUT.parent, OUTPUT):
        local_dir(folder)
    verify = verify_only or OUTPUT.exists()
    if verify:
        check_saved(OUTPUT)
    scratch = ROOT / ".research"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="whole-", dir=scratch) as directory:
        stage = Path(directory)
        source = stage / "V80.blend"
        shutil.copyfile(MASTER, source)
        if source.samefile(MASTER) or checksum(source) != V80:
            raise ValueError("The isolated source copy did not verify.")
        target = OUTPUT if verify else stage / "result"
        if not verify:
            target.mkdir()
        env = dict(os.environ, TMPDIR=directory, TEMP=directory, TMP=directory,
                   PYTHONDONTWRITEBYTECODE="1")
        subprocess.run([str(blender), "--background", "--factory-startup", "--disable-autoexec",
                        str(source), "--python-exit-code", "1", "--python", str(HERE / "whole.py"),
                        "--", "verify" if verify else "build", str(target)],
                       cwd=ROOT, env=env, check=True)
        inputs()
        result = check_saved(target)
        if not verify:
            OUTPUT.parent.mkdir(exist_ok=True)
            local_dir(OUTPUT.parent)
            # Exclusive directory creation also protects concurrent builds.
            OUTPUT.mkdir()
            for name in (AIRCRAFT, REPORT):
                (target / name).rename(OUTPUT / name)
            check_saved(OUTPUT)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", help="Path to Blender, tested with 5.1.1 on Mac")
    parser.add_argument("--verify", action="store_true", help="Require and check an existing build")
    args = parser.parse_args(argv)
    try:
        report = assemble(executable(args.blender), args.verify)
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print("Phase 7 verification stopped:", exc, file=sys.stderr)
        return 2
    print("Verified", (OUTPUT / AIRCRAFT).relative_to(ROOT))
    print("SHA-256", report["aircraft"])
    print("Blender study only. Studio and DCS are separate.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
