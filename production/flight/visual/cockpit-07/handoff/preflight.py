"""Inspect V80 checkout identity and inventory optional Windows evidence. Read only."""
import argparse
import hashlib
from io import SEEK_END
import json
from pathlib import Path
import runpy
import sys

# Stay in this checkout even when its production/check.py is missing.
ROOT = (Path(__file__).resolve().parent / "../../../../..").resolve()

SOURCE = "09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd"
VIEWS = ["lod", "reload", "simulator", "viewer"]
DOCS = ("flight/WINDOWS.md", "flight/FIRST_FLIGHT.md", "flight/testbench/WINDOWS-CHECKS.md",
        "flight/studio/HANDOFF.md")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def regular(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size > 0,
            f"Missing, empty or linked file {path.name}")
    return path


def check_capture(stream, kind, role):
    header = stream.read(16)
    if kind == ".png" and header == b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        end = b"\x00\x00\x00\x00IEND\xae\x42\x60\x82"
    elif kind in {".jpg", ".jpeg"} and len(header) == 16 and header.startswith(b"\xff\xd8\xff"):
        end = b"\xff\xd9"
    else:
        raise ValueError(f"{role} requires a matching PNG or JPEG signature")
    offset = stream.seek(-len(end), SEEK_END)
    require(offset > len(header) and stream.read() == end, f"{role} capture is empty or missing its end marker")
    stream.seek(0)


def digest(path, capture=None):
    h = hashlib.sha256()
    with regular(path).open("rb") as stream:
        if capture:
            check_capture(stream, path.suffix.lower(), capture)
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path):
    return regular(path).read_text(encoding="utf-8-sig")


def identity(master, log, inventory):
    require(master == log["saved"] == inventory["source"] == SOURCE,
            "Master, V80 log and Studio inventory must all identify the recorded V80 bytes")
    actions = inventory["actions"]
    require(isinstance(actions, list) and all(isinstance(a, str) and a.strip() for a in actions)
            and len(set(actions)) == len(actions), "Studio inventory must list distinct action names")
    require(log["objects"] == inventory["objects_in_file"] and log["packed"] == inventory["packed_images"]
            and log["preserved"]["actions"] == inventory["actionNamesMatched"] == len(actions),
            "V80 object, packed image or action count disagrees with the Studio inventory")
    return dict(sha256=master, objects=log["objects"], packed_images=log["packed"],
                actions=log["preserved"]["actions"])


def evidence(paths):
    """Only inventory files explicitly designated by the caller or a recorded P6 review."""
    records = {}
    seen = {}
    for role in VIEWS + ["runtime_log"]:
        path = paths.get(role)
        if path is None:
            records[role] = "NOT SUPPLIED"
            continue
        if role == "runtime_log":
            require(path.suffix.lower() in {".md", ".txt", ".log"}, "Expected a .md, .txt or .log runtime log")
            log = read(path)
            require(log.strip() and "\x00" not in log, "Expected a nonblank UTF-8 runtime log")
        else:
            fingerprint = digest(path, capture=role)
            if fingerprint in seen:
                raise ValueError(f"Identical capture bytes for {seen[fingerprint]} and {role}")
            seen[fingerprint] = role
        records[role] = "SUPPLIED"
    return records


# Only the part copied into a new local run is pinned. Updating it is a
# deliberate review of the blank form, never a way to reuse a filled record.
BLANK_SESSION = "c9f72ee9cc1a2c3e04acd1d766a99b5fd65a4916a4d3d1d8915f045fdd71ca1f"


def blank_session(text):
    """Return the reviewed empty form, with identical line endings on both hosts."""
    lines = text.splitlines()
    heading = "## Test session"
    require(lines.count(heading) == 1, "Missing or repeated Test session in WINDOWS-CHECKS.md")
    form = "\n".join(lines[lines.index(heading):]) + "\n"
    require(hashlib.sha256(form.encode("utf-8")).hexdigest() == BLANK_SESSION,
            "WINDOWS-CHECKS.md differs from the reviewed blank form. Keep observations in local RESULTS.md.")
    return form


def inspect(paths):
    production = ROOT / "production"
    checker = runpy.run_path(str(regular(production / "check.py")))
    require(set(VIEWS) == checker["VIEWS"][5], "Handoff options disagree with the P6 view keys")
    registry = json.loads(read(production / "COMPONENT_REGISTRY.json"))
    active, _ = checker["check"](registry)
    require(active >= 6, "The Windows handoff expects P5 on record")
    scope = sorted(row["id"] for row in registry["components"] if row["from"] <= 6)
    require({"edm", "lod", "state"} <= set(scope), "P6 is missing edm, lod or state")
    for doc in DOCS:
        text = read(production / doc)
        require(text.strip(), f"Blank handoff document {doc}")
        if doc == "flight/testbench/WINDOWS-CHECKS.md":
            blank_session(text)
    require(SOURCE in read(production / DOCS[0]).lower(), "Windows guide lacks the V80 digest")
    log = json.loads(read(production / "evidence/mk1-exterior/log/V80.json"))
    inventory = json.loads(read(production / "evidence/mac-studio-05/final/inventory.json"))
    baseline = identity(digest(ROOT / "Tejas-Mk1.blend"), log, inventory)
    registered = active > 6
    origin = "caller" if paths else "none"
    if registered and not paths:
        review = registry["reviews"][5]
        directory = production / "evidence" / review["revision"]
        paths = {key: directory / review["captures"][key] for key in VIEWS}
        paths["runtime_log"] = directory / review["runtime_log"]
        origin = "registry " + review["revision"]
    coverage = {k: "recorded" if registered else registry["work"].get(k, "pending") for k in scope}
    return dict(v80=baseline, guides=list(DOCS), p6_components=coverage,
                evidence_source=origin, evidence=evidence(paths), runtime="UNVERIFIED by preflight")


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-evidence", action="store_true",
                        help="Return 1 if one or more evidence inputs are absent")
    parser.add_argument("--json", action="store_true")
    for role in VIEWS + ["runtime_log"]:
        parser.add_argument("--" + role.replace("_", "-"), type=Path, metavar="FILE")
    options = parser.parse_args(args)
    paths = {k: v for k, v in vars(options).items() if isinstance(v, Path)}
    try:
        report = inspect(paths)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, SyntaxError, ImportError) as exc:
        message = exc.strerror if isinstance(exc, OSError) else str(exc)
        print(json.dumps({"error": message}) if options.json else f"Invalid handoff input: {message}",
              file=sys.stderr)
        return 2
    if options.json:
        print(json.dumps(report, indent=2))
    else:
        print("V80 matches", report["v80"]["sha256"])
        print("Handoff documents", len(report["guides"]))
        parts = report["p6_components"]
        print("P6 groups", len(parts), "|", ", ".join(f"{k} {parts[k]}" for k in ("edm", "lod", "state")))
        print("Evidence source", report["evidence_source"])
        for role, state in report["evidence"].items():
            print(role, state)
        print("Runtime", report["runtime"])
    return int(options.require_evidence and "NOT SUPPLIED" in report["evidence"].values())


if __name__ == "__main__":
    sys.exit(main())
