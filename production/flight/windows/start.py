"""Check the handoff and optionally begin a local test record. Never touch DCS."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import runpy
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
FLIGHT = ROOT / "production/flight"
PREFLIGHT = FLIGHT / "visual/cockpit-07/handoff/preflight.py"
INVENTORY = ROOT / "production/evidence/mac-studio-05/final/inventory.json"
INVENTORY_SHA = "73455c2121ec4c791d68f25ff4b2a51bb1ba57c7c611206314cf641194a02460"
MANIFEST = ROOT / "production/evidence/mac-integration-03/review-12h/preflight.json"
# This is the source list tested on Mac. A later change needs a new reviewed list.
MANIFEST_SHA = "a58b41094da6044b184f158e0f3374a3f00d7f595691148c9fd9fa6dfb23c996"


def check_module(directory, manifest):
    """Check the exact module from the archived preflight without running Lua."""
    raw = manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA:
        raise ValueError("Source manifest differs from the reviewed Phase 3 record")
    record = json.loads(raw)
    expected = {entry["path"]: entry["sha256"] for entry in record["files"]}
    source = directory / record["module"]
    if source.name not in {item.name for item in directory.iterdir()}:
        raise ValueError("Check the spelling and case of the module directory")
    if source.is_symlink() or not source.is_dir() or source.resolve() != source:
        raise ValueError("Expected a local Tejas-Mk1 source directory")
    found = {}
    for path in source.rglob("*"):
        key = path.relative_to(directory).as_posix()
        if path.is_symlink() or path.resolve() != path:
            raise ValueError("Unexpected link in module source")
        if path.is_file():
            if key not in expected:
                raise ValueError("Extra or differently named file in module source")
            found[key] = hashlib.sha256(path.read_bytes()).hexdigest()
        elif not path.is_dir() or not any(name.startswith(key + "/") for name in expected):
            raise ValueError("Extra or differently named directory in module source")
    changed = [k for k, v in expected.items() if found.get(k) != v]
    if changed:
        raise ValueError("Missing or changed Lua source: " + ", ".join(changed))
    return dict(manifest=MANIFEST_SHA, files=found, references=len(record["references"]))


def revision():
    def git(*args):
        return subprocess.run(["git", "--no-optional-locks", *args], cwd=ROOT,
                              capture_output=True, check=True, timeout=30).stdout.strip()

    try:
        if not (ROOT / ".git").exists():
            return None, None
        commit = git("rev-parse", "--verify", "HEAD").decode("ascii")
        dirty = bool(git("status", "--porcelain", "--untracked-files=normal"))
        return commit, dirty
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None, None


def inventory_result(output):
    """Compare the actual Blender measurements. Only the host version may differ."""
    prefix = b"TEJAS_INVENTORY "
    records = [line[len(prefix):] for line in output.splitlines() if line.startswith(prefix)]
    if len(records) != 1:
        raise ValueError("Expected one Blender inventory")
    observed = json.loads(records[0])
    if not isinstance(observed, dict):
        raise ValueError("Invalid Blender inventory")
    version = observed.pop("blender", None)
    if not isinstance(version, str) or not version.strip():
        raise ValueError("Missing Blender version")
    baseline = INVENTORY.read_bytes()
    if hashlib.sha256(baseline).hexdigest() != INVENTORY_SHA:
        raise ValueError("Reference inventory differs from the Mac record")
    expected = json.loads(baseline)
    # The Studio wrapper appends these fields after Blender exits.
    for key in ("actionNamesMatched", "edmArgumentsVerified", "viewer", "dcs", "runtimeLODs", "blender"):
        del expected[key]
    missing = set(expected) ^ set(observed)
    # Keep booleans distinct from integer counts, including nested fields.
    changed = {key for key in expected.keys() & observed.keys()
               if json.dumps(expected[key], sort_keys=True) != json.dumps(observed[key], sort_keys=True)}
    if missing or changed:
        raise ValueError("Blender " + version + " inventory mismatch: " + ", ".join(sorted(missing | changed)))
    return dict(version=version, reference_sha256=INVENTORY_SHA, frame=observed["frame"],
                surfaces=observed["visible_surface_objects"],
                triangles=observed["visible_surface_totals"]["evaluated_triangles"])


def check_blender(executable, source, digest):
    """Run the existing Studio inventory on a disposable copy, without Node or Lua."""
    if not executable.is_absolute() or not executable.is_file():
        raise ValueError("Supply the full path to the installed Blender executable")
    master = ROOT / "Tejas-Mk1.blend"
    base = ROOT / ".research/phase5"
    for folder in (base.parent, base):
        if folder.is_symlink() or folder.resolve() != folder:
            raise ValueError("Expected a local .research/phase5 directory")
        folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="inventory-", dir=base) as directory:
        copy = Path(directory) / "V80-live.blend"
        shutil.copyfile(master, copy)
        if copy.samefile(master) or digest(copy) != source:
            raise ValueError("Could not isolate a matching V80 copy")
        env = dict(os.environ, TMPDIR=directory, TMP=directory, TEMP=directory, PYTHONDONTWRITEBYTECODE="1")
        try:
            result = subprocess.run([str(executable), "--background", "--factory-startup",
                                     "--disable-autoexec", str(copy), "--python-exit-code", "1",
                                     "--python", str(FLIGHT / "studio/inspect-copy.py")],
                                    capture_output=True, timeout=120, env=env)
        except subprocess.TimeoutExpired as exc:
            raise ValueError("Blender did not finish the inventory within 120 seconds") from exc
        finally:
            if digest(master) != source or digest(copy) != source:
                raise ValueError("V80 bytes changed during inspection")
        if result.returncode:
            # Keep diagnostics on this console. Never copy them into the worksheet.
            log = (result.stdout or b"") + b"\n" + (result.stderr or b"")
            message = log.decode("utf-8", "replace").replace(str(ROOT), "<project>")
            tail = " | ".join(line.strip() for line in message.splitlines()[-8:] if line.strip())
            detail = tail.encode("ascii", "backslashreplace").decode("ascii")[-600:]
            raise ValueError(f"Blender inspection exited with code {result.returncode}. {detail}")
        return inventory_result(result.stdout)


def inspect(blender=None):
    preflight = runpy.run_path(str(PREFLIGHT))
    source = preflight["inspect"]({})
    package = check_module(FLIGHT / "module", MANIFEST)
    commit, dirty = revision()
    report = dict(utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  host=platform.system(), python=platform.python_version(),
                  revision=commit, local_changes=dirty, source=source, module=package)
    if blender is not None:
        report["blender"] = check_blender(blender, source["v80"]["sha256"], preflight["digest"])
    return report


def worksheet(report):
    text = (FLIGHT / "testbench/WINDOWS-CHECKS.md").read_text(encoding="utf-8-sig")
    form = runpy.run_path(str(PREFLIGHT))["blank_session"](text)
    # The session lives in build/windows/<run>, three levels below the root.
    checks = form.replace("](../", "](../../../production/flight/")
    changes = {True: "yes", False: "no", None: "unconfirmed"}[report["local_changes"]]
    return f"""# Tejas Mk1 · Local run

[Start guide](../../../WINDOWS_START.md) · [Source record](SOURCE.json)

Created {report['utc']} on {report['host']}. Revision `{report['revision'] or 'unconfirmed'}`.
Local changes at creation — {changes}.
V80 SHA-256 `{report['source']['v80']['sha256']}`.

The source files matched the Mac record. All simulator results require direct observation.
Keep local paths, game logs, controller serials and screenshots private.

{checks}"""


def begin(report, root=ROOT):
    text = worksheet(report)
    directory = root / "build/windows"
    if directory.resolve() != directory or any(p.is_symlink() for p in (directory, directory.parent)):
        raise ValueError("Expected a local build/windows directory")
    directory.mkdir(parents=True, exist_ok=True)
    # Exclusive creation protects prior observations, even during concurrent starts.
    stamp = report["utc"][:19].replace("-", "").replace(":", "") + "Z"
    for n in range(100):
        dest = directory / ("run-" + stamp + (f"-{n}" if n else ""))
        try:
            dest.mkdir()
            break
        except FileExistsError:
            continue
    else:
        raise ValueError("Too many runs with this timestamp")
    (dest / "SOURCE.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (dest / "RESULTS.md").write_text(text, encoding="utf-8")
    return dest.relative_to(root)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--new", action="store_true", help="Create an ignored local run under build/windows")
    parser.add_argument("--blender", type=Path, metavar="EXE",
                        help="Check frame 1 with a full path to an installed Blender executable")
    args = parser.parse_args(argv)
    try:
        report = inspect(args.blender)
        dest = begin(report) if args.new else None
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, IndexError, ImportError) as exc:
        print("Handoff check failed:", exc, file=sys.stderr)
        return 2
    source = report["source"]
    print(f"V80 {source['v80']['sha256']} | P5 on record")
    print(f"Module matches {len(report['module']['files'])} Lua files in the Mac input study")
    if report["revision"] is None:
        print("Git revision and local changes unconfirmed. Record the source of the copy in the worksheet.")
    else:
        print("Revision", report["revision"], "| local changes", report["local_changes"])
    if "blender" in report:
        info = report["blender"]
        print(f"Blender {info['version']} | matched frame {info['frame']} | "
              f"{info['surfaces']} visible surfaces | {info['triangles']} evaluated triangles")
    print("No DCS or exporter test performed. Check the separate Phase 7 R3 package on Windows.")
    if dest:
        print("Local run:", (dest / "RESULTS.md").as_posix())
    print("Next: follow WINDOWS_START.md. Use one local record for the session and stock-aircraft test.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
