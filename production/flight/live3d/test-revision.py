"""Exercise rig.check_copy against a temporary Studio registry without Blender."""
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch


def run(root):
    with patch.dict(sys.modules, bpy=SimpleNamespace(data=SimpleNamespace())):
        import rig

    production = root / "production"
    session = root / ".research/phase5/session-test"
    rig.__file__ = str(production / "flight/live3d/rig.py")
    rig.V80 = sha256(b"V80").hexdigest()
    releases = {"V89": "cockpit-23", "V90": "cockpit-25", "V100": "cockpit-45"}
    results = []

    def write(path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def check(path, *flags, reject=False, changed=None):
        rig.bpy.data.filepath = str(path)
        rig.sys = SimpleNamespace(argv=["test", "--", str(session), *flags])
        try:
            result = rig.check_copy()
        except RuntimeError as error:
            ok, outcome = reject, f"rejected ({error})"
        else:
            ok, outcome = not reject and result == path, f"accepted {result.name}"
        results.append(ok)
        label = f"[changed {changed.name}] " if changed else ""
        print("PASS" if ok else "FAIL", label + path.name, *flags, "->", outcome)

    write(production / "flight/studio/aircraft.json", json.dumps(releases).encode())
    write(root / "Tejas-Mk1.blend", b"V80")
    control = write(session / "V80-live.blend", b"V80")
    check(control)
    check(control, "--studio", "--observe")
    # Include prepare.mjs's revision-like spellings and an unregistered number.
    for flag in ("--v89", "--v90", "--v100", "--v91", "--v9000", "--v83x",
                 "--v82.1", "--V83", "--v", "--v=83", "--v-90", "--v.90"):
        check(control, "--studio", flag, "--observe", reject=True)

    for revision, folder in releases.items():
        data = revision.encode()
        flags = ("--studio", "--" + revision.lower())
        original = write(production / f"art/Tejas-Mk1/Tejas-Mk1-{revision}.blend", data)
        manifest = production / "evidence" / folder / "manifest.json"
        write(manifest, json.dumps({"aircraft_sha256": sha256(data).hexdigest()}).encode())
        copy = write(session / f"{revision}-live.blend", data)
        check(copy, *flags)
        check(copy, *flags, "--observe")
        check(write(session / revision, data), *flags, "--observe", reject=True)
        wrong = "--v100" if revision == "V90" else "--v90"
        check(copy, "--studio", wrong, "--observe", reject=True)
        stale = json.dumps({"aircraft_sha256": "0" * 64}).encode()
        for file, altered in ((copy, b"edit"), (original, b"edit"), (manifest, stale)):
            saved = file.read_bytes()
            file.write_bytes(altered)
            check(copy, *flags, "--observe", reject=True, changed=file)
            file.write_bytes(saved)
    print(f"{sum(results)} passed, {results.count(False)} failed")
    return all(results)


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[3] / ".research"
    folder.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=folder) as tmp:
        raise SystemExit(0 if run(Path(tmp)) else 1)
