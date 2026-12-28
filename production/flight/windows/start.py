"""Check the handoff and optionally begin a local test record. Never touch DCS."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
FLIGHT = ROOT / "production/flight"
PREFLIGHT = FLIGHT / "visual/cockpit-07/handoff/preflight.py"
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


def inspect():
    source = runpy.run_path(str(PREFLIGHT))["inspect"]({})
    package = check_module(FLIGHT / "module", MANIFEST)
    commit, dirty = revision()
    return dict(utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                host=platform.system(), python=platform.python_version(),
                revision=commit, local_changes=dirty, source=source, module=package)


def worksheet(report):
    text = (FLIGHT / "testbench/WINDOWS-CHECKS.md").read_text(encoding="utf-8-sig")
    form = runpy.run_path(str(PREFLIGHT))["blank_session"](text)
    # The session lives in build/windows/<run>, three levels below the root.
    checks = form.replace("](../", "](../../../production/flight/")
    changes = {True: "yes", False: "no", None: "unknown"}[report["local_changes"]]
    return f"""# Tejas Mk1 · Local run

[Start guide](../../../WINDOWS_START.md) · [Source record](SOURCE.json)

Created {report['utc']} on {report['host']}. Revision `{report['revision'] or 'unknown'}`.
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
    args = parser.parse_args(argv)
    try:
        report = inspect()
        dest = begin(report) if args.new else None
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, IndexError, ImportError) as exc:
        print("Handoff check failed:", exc, file=sys.stderr)
        return 2
    source = report["source"]
    print(f"V80 {source['v80']['sha256']} | P5 on record")
    print(f"Module matches {len(report['module']['files'])} Lua files in the Mac input study")
    print("Revision", report["revision"] or "unknown", "| local changes", report["local_changes"])
    print("Windows and DCS untested by this command. No flyable module is included.")
    if dest:
        print("Local run:", (dest / "RESULTS.md").as_posix())
    print("Next: follow WINDOWS_START.md. Use one local record for the session and stock-aircraft test.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
