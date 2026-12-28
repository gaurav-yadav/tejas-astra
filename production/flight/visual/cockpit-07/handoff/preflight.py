"""Inspect V80 checkout identity and inventory optional Windows evidence. Read only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

# Load the existing registry validator from this checkout, never a supplied folder.
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "production/check.py").is_file())
sys.path.insert(0, str(ROOT / "production"))
import check

SOURCE = "09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd"
VIEWS = sorted(check.VIEWS[5])
DOCS = ("flight/WINDOWS.md", "flight/FIRST_FLIGHT.md", "flight/testbench/WINDOWS-CHECKS.md",
        "flight/studio/HANDOFF.md")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def regular(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size > 0,
            f"Missing, empty or linked file {path.name}")
    return path


def digest(path):
    h = hashlib.sha256()
    with regular(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path):
    return regular(path).read_text(encoding="utf-8-sig")


def identity(master, log, inventory):
    require(master == log["saved"] == inventory["source"] == SOURCE,
            "Master, V80 log and Studio inventory must all identify the recorded V80 bytes")
    require(log["objects"] == inventory["objects_in_file"] and log["packed"] == inventory["packed_images"]
            and log["preserved"]["actions"] == inventory["actionNamesMatched"] == len(inventory["actions"]),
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
        fingerprint = digest(path)
        if role == "runtime_log":
            require(path.suffix.lower() in {".md", ".txt", ".log"} and read(path).strip(),
                    "Expected a nonblank UTF-8 runtime log (.md, .txt or .log)")
        else:
            with path.open("rb") as stream:
                header = stream.read(16)
            kind = path.suffix.lower()
            require((kind == ".png" and header.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"))
                    or (kind in {".jpg", ".jpeg"} and header.startswith(b"\xff\xd8\xff")),
                    f"{role} requires a matching PNG or JPEG signature")
            if fingerprint in seen:
                raise ValueError(f"Identical capture bytes for {seen[fingerprint]} and {role}")
            seen[fingerprint] = role
        records[role] = "SUPPLIED"
    return records


def inspect(paths):
    production = ROOT / "production"
    registry = json.loads(read(production / "COMPONENT_REGISTRY.json"))
    active, _ = check.check(registry)
    require(active >= 6, "The Windows handoff expects P5 on record")
    scope = sorted(row["id"] for row in registry["components"] if row["from"] <= 6)
    require({"edm", "lod", "state"} <= set(scope), "P6 is missing edm, lod or state")
    for doc in DOCS:
        require(read(production / doc).strip(), f"Blank handoff document {doc}")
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
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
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
