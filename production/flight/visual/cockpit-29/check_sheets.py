"""Check V92 artwork inputs in a staged or extracted folder. No DDS/EDM check."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

MANIFEST = Path(__file__).absolute().parents[3] / 'evidence/cockpit-29/manifest.json'
V92 = 'e51912b08597b75c39e12c7ddcf3dbf69ee38bb29751d6dcd543c53e1ba71982'
SHEETS = {
    'C08': ('controls', 'height', 'light', 'rm'),
    'C09': ('seat', 'surface'),
    'C10': ('back', 'surface'),
    'C11': ('surface', 'trim'),
}


def check_path(path, directory=False):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f'Symlink or junction refused: {path}')
    if directory and not stat.S_ISDIR(info.st_mode):
        raise ValueError(f'Expected a directory: {path}')
    if not directory and not stat.S_ISREG(info.st_mode):
        raise ValueError(f'Expected a regular file: {path}')


def check_folder(folder):
    # Inspect ancestors from the root before accessing anything beneath them.
    for part in (*reversed(folder.parents), folder):
        check_path(part, directory=True)


def expected_sheets():
    check_folder(MANIFEST.parent)
    check_path(MANIFEST)
    record = json.loads(MANIFEST.read_text(encoding='utf-8'))
    if record['aircraft_sha256'] != V92:
        raise ValueError('Wrong aircraft revision')
    expected = {}
    for group, labels in SHEETS.items():
        for label in labels:
            stem = f'tj_{group.lower()}_{label}'
            expected[stem + '.png'] = record['maps'][group][stem]
    return expected


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, help='Folder containing the ten original PNGs')
    folder = parser.parse_args(argv).folder.absolute()
    try:
        expected = expected_sheets()
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(f'Invalid C29 manifest: {error}')
    try:
        check_folder(folder)
        names = set(os.listdir(folder))
    except (OSError, ValueError) as error:
        parser.error(str(error))

    failed = False
    for name, digest in expected.items():
        path = folder / name
        try:
            if name not in names:
                raise ValueError(f'Missing: {name}')
            check_path(path)
            actual = hashlib.sha256()
            with path.open('rb') as stream:
                for block in iter(lambda: stream.read(1 << 20), b''):
                    actual.update(block)
            if actual.hexdigest() != digest:
                raise ValueError(f'Stale: {name} (SHA-256 mismatch)')
        except (OSError, ValueError) as error:
            print(error, file=sys.stderr)
            failed = True
    if failed:
        return 1
    print(f'V92 artwork inputs only - {len(expected)} original PNGs match C29 SHA-256. No DDS/EDM check.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
