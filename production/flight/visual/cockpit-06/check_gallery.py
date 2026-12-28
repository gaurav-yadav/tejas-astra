"""Read-only offline QA for production/evidence/cockpit-06. Uses Pillow like review.py."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

from PIL import Image
from sources import verify_capture

GALLERY = Path("production/evidence/cockpit-06")
# Match inline images and links (including linked images), and reference definitions.
LINK = re.compile(r'(?:\]\(|^ {0,3}\[[^\]]+\]:)\s*(?:<([^>]+)>|((?:[^\s()]|\([^()]*\))+))')
JOB = re.compile(r"[A-Za-z0-9]+\.[a-z]+")
HASH = re.compile(r"[a-fA-F0-9]{64}")


def links(text):
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker and not fence:
            fence = marker[1]
        elif fence:
            if line.strip().startswith(fence):
                fence = None
        else:
            for match in LINK.finditer(re.sub(r"`[^`]*`", "", line)):
                yield number, match[1] or match[2]


def check(root):
    issues = []
    files = {p for p in root.rglob("*") if p.is_file() and not p.is_symlink()}
    docs = sorted(p for p in files if p.suffix.lower() == ".md")
    logs = sorted(p for p in files if p.name == "captures.json")
    images = {p for p in files if p.suffix.lower() in {".jpg", ".jpeg"}}
    records = {}
    local = 0
    if not docs:
        issues.append("No Markdown pages found")
    if not logs:
        issues.append("No captures.json records found")

    for doc in docs:
        name = doc.relative_to(root)
        try:
            text = doc.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            issues.append(f"{name} — {exc}")
            continue
        for line, url in links(text):
            try:
                dest = urlsplit(url)
                if dest.scheme or dest.netloc or not dest.path:
                    continue
                path = (doc.parent / unquote(dest.path)).resolve()
            except (ValueError, OSError, RuntimeError) as exc:
                issues.append(f"{name}:{line} — invalid destination {url!r} ({exc})")
                continue
            # The research page also cites other galleries and online sources.
            if not path.is_relative_to(root):
                continue
            local += 1
            if path not in files and path / "README.md" not in files:
                issues.append(f"{name}:{line} — missing destination {url}")

    for log in logs:
        name = log.relative_to(root)
        try:
            rows = json.loads(log.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            issues.append(f"{name} — {exc}")
            continue
        if not isinstance(rows, list) or not rows:
            issues.append(f"{name} — expected a nonempty list of captures")
            continue
        for index, row in enumerate(rows, 1):
            label = f"{name} record {index}"
            job = row.get("job") if isinstance(row, dict) else None
            if not isinstance(job, str) or not JOB.fullmatch(job):
                issues.append(f"{label} — invalid job {job!r}")
                continue
            image = log.parent / (job + ".jpg")
            if image in records:
                issues.append(f"{label} — duplicate job {job}")
                continue
            records[image] = row
            try:
                verify_capture(root, log.parent.name, row)
            except (ValueError, OSError, AttributeError) as exc:
                issues.append(f"{label} — {exc}")
            if image not in images:
                issues.append(f"{label} — missing {image.name}")
            for field in ("source", "sha256", "jpegSHA256"):
                if not HASH.fullmatch(str(row.get(field, ""))):
                    issues.append(f"{label} — invalid {field}")
            size = row.get("size")
            if "size" in row and not (isinstance(size, list) and len(size) == 2
                                      and all(type(n) is int and n > 0 for n in size)):
                issues.append(f"{label} — invalid size {size!r}")

    for image in sorted(images):
        name = image.relative_to(root)
        row = records.get(image, {})
        if not row:
            issues.append(f"{name} — no matching capture record")
        try:
            data = image.read_bytes()
            # sha256 is the source PNG hash. Only jpegSHA256 describes this file.
            if "jpegSHA256" in row and sha256(data).hexdigest() != str(row["jpegSHA256"]).lower():
                issues.append(f"{name} — JPEG SHA-256 mismatch")
            with Image.open(BytesIO(data), formats=["JPEG"]) as jpg:
                if "size" in row and list(jpg.size) != row["size"]:
                    issues.append(f"{name} — got {list(jpg.size)}, expected {row['size']!r}")
                jpg.load()
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            issues.append(f"{name} — unreadable JPEG ({exc})")

    summary = (f"{len(docs)} pages, {local} local links, {len(logs)} capture lists, "
               f"{len(records)} records, {len(images)} JPEGs")
    return summary, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, help="gallery or repository root")
    parser.add_argument("--root", dest="directory", type=Path, help="gallery or repository root")
    args = parser.parse_args()
    if args.root and args.directory:
        parser.error("Supply the root only once")
    default = next((p for p in Path(__file__).resolve().parents if (p / GALLERY).is_dir()), Path.cwd())
    root = (args.directory or args.root or default).resolve()
    if (root / GALLERY).is_dir():
        root = root / GALLERY
    if not root.is_dir():
        parser.error(f"Gallery not found at {root}")
    summary, issues = check(root)
    for issue in issues:
        print(issue, file=sys.stderr)
    print(f"FAIL · {len(issues)} issues · {summary}" if issues else f"PASS · {summary}")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
