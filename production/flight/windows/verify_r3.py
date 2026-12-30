"""Compare only the V80 Phase 7 R3 player and mission files. No installs or edits."""
import argparse
from hashlib import sha256
from pathlib import Path
import stat
import sys


SOURCE = Path(__file__).parent / "phase7"
FOLDERS = ("Mods/aircraft/TejasV80", "Missions/TejasV80")
# Original 84 player files and 3 missions from d7c93b67, including exact path case.
R3_DIGEST = "8314578cad2240fb20033d94a0b8b963bbf443664d5dd9a056597d9dad5d2392"


def fingerprint(files):
    entries = (f"{files[name]}  {name}\n" for name in sorted(files))
    return sha256("".join(entries).encode("utf-8")).hexdigest()


def file_type(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("A link or reparse point would redirect the check.")
    return info.st_mode


def inventory(root, expected=None):
    """Skip unrelated branches of the profile. Never open unexpected installed files."""
    if not stat.S_ISDIR(file_type(root)):
        raise ValueError("Expected a directory.")
    folders = None
    if expected is not None:
        folders = {p.as_posix() for name in expected for p in Path(name).parents}
    files, extra = {}, 0
    pending = []
    for folder in FOLDERS:
        path = root
        for component in Path(folder).parts:
            path /= component
            try:
                if not stat.S_ISDIR(file_type(path)):
                    raise ValueError("Expected an R3 directory.")
            except FileNotFoundError:
                break
        else:
            pending.append(path)
    while pending:
        for path in pending.pop().iterdir():
            name = path.relative_to(root).as_posix()
            if expected is not None and name not in folders and name not in expected:
                extra += 1
                continue
            kind = file_type(path)
            if stat.S_ISDIR(kind) and (expected is None or name in folders):
                pending.append(path)
            elif stat.S_ISREG(kind) and (expected is None or name in expected):
                digest = sha256()
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(chunk)
                files[name] = digest.hexdigest()
            else:
                raise ValueError("Unexpected entry type in R3 folders.")
    return files, extra


def verify(profile=None):
    reference, _ = inventory(SOURCE)
    if fingerprint(reference) != R3_DIGEST:
        print("R3 source mismatch. Check the clean phase7 package at d7c93b67.", file=sys.stderr)
        return 2
    print("R3 source matches d7c93b67 | 84 player files + 3 missions")
    if profile is None:
        print("Source only. No installed files checked.")
        return 0
    if not stat.S_ISDIR(file_type(profile)) or profile.samefile(SOURCE):
        print("Select the active Saved Games profile directory.", file=sys.stderr)
        return 2
    installed, extra = inventory(profile, reference)
    missing = sorted(reference.keys() - installed.keys())
    changed = sorted(name for name in installed if installed[name] != reference[name])
    matched = len(installed) - len(changed)
    print(f"Profile | {matched}/87 identical | {len(missing)} missing | "
          f"{len(changed)} changed | {extra} extra entries")
    for label, paths in (("Missing", missing), ("Changed", changed)):
        for path in paths[:8]:
            print(label, path)
        if len(paths) > 8:
            print(label, "and", len(paths) - 8, "more")
    if missing or changed or extra:
        print("Review the selected profile and preserve local changes. No files modified.")
        return 1
    print("The two selected R3 folders match. Confirm which aircraft DCS loads in the game.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--profile", type=Path, help="active DCS Saved Games profile directory")
    args = parser.parse_args(argv)
    try:
        return verify(args.profile)
    except (OSError, ValueError):
        print("Check the source and profile paths, file access and redirected folders.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
