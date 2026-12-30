"""Exercise the artwork checker with in-memory files only."""
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import stat
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import check_sheets as sheets


class Sheets(unittest.TestCase):
    def setUp(self):
        self.folder = Path('Staged artwork/Original PNGs').absolute()
        self.files = {}
        self.maps = {}
        for group, labels in sheets.SHEETS.items():
            self.maps[group] = {}
            for label in labels:
                stem = f'tj_{group.lower()}_{label}'
                self.files[stem + '.png'] = stem.encode()
                self.maps[group][stem] = sha256(stem.encode()).hexdigest()
        self.out, self.err = StringIO(), StringIO()

    def check(self, link=None, junction=None):
        def lstat(path):
            if path == junction:
                return SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
            self.assertNotIn(junction, path.parents)
            if path == link:
                return SimpleNamespace(st_mode=stat.S_IFLNK)
            file = path == sheets.MANIFEST or path.parent == self.folder
            return SimpleNamespace(st_mode=stat.S_IFREG if file else stat.S_IFDIR)

        def open_png(path, mode):
            self.assertEqual((path.parent, mode), (self.folder, 'rb'))
            self.assertNotEqual(path, link)
            return BytesIO(self.files[path.name])

        record = json.dumps(dict(aircraft_sha256=sheets.V92, maps=self.maps))
        with patch.object(Path, 'lstat', lstat), patch.object(Path, 'open', open_png), \
             patch.object(Path, 'read_text', return_value=record), \
             patch.object(sheets.os, 'listdir', return_value=list(self.files)), \
             redirect_stdout(self.out), redirect_stderr(self.err):
            return sheets.main([str(self.folder)])

    def test_extra_artwork_is_ignored(self):
        self.files['other artwork.png'] = object()  # Must never be opened.
        self.assertEqual(self.check(), 0)
        self.assertEqual(len(self.out.getvalue().splitlines()), 1)
        self.assertIn('10 original PNGs', self.out.getvalue())
        self.assertIn('No DDS/EDM check', self.out.getvalue())

    def test_missing_and_stale_together(self):
        self.files['replacement.png'] = self.files.pop('tj_c11_trim.png')
        self.files['tj_c08_light.png'] = b'old'
        self.assertEqual(self.check(), 1)
        self.assertIn('Missing: tj_c11_trim.png', self.err.getvalue())
        self.assertIn('Stale: tj_c08_light.png', self.err.getvalue())
        self.assertEqual(self.out.getvalue(), '')

    def test_linked_sheet_is_never_opened(self):
        self.assertEqual(self.check(link=self.folder / 'tj_c09_seat.png'), 1)
        self.assertIn('tj_c09_seat.png', self.err.getvalue())

    def test_junction_stops_before_descending(self):
        with self.assertRaises(SystemExit) as error:
            self.check(junction=self.folder.parent)
        self.assertEqual(error.exception.code, 2)
        self.assertIn('junction', self.err.getvalue())


if __name__ == '__main__':
    unittest.main()
