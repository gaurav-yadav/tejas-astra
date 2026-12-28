"""Run beside review.py with python -B -m unittest discover -s <directory>."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image
import review

VIEWS = ('keys.day', 'mfd.day', 'keys.night')


class Gallery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.src, self.dest = root / 'renders', root / 'gallery'
        master = root / 'Tejas-Mk1.blend'
        master.write_bytes(b'test master only')
        context = patch.multiple(review, root=root, src=self.src, dest=self.dest,
                                 v80=hashlib.sha256(master.read_bytes()).hexdigest())
        context.start()
        self.addCleanup(context.stop)
        for folder, revision, shift in [('before', 'base', 0), ('after', 'satin', 8)]:
            directory = self.src / folder
            directory.mkdir(parents=True)
            for index, key in enumerate(VIEWS):
                path = directory / (key + '.png')
                image = Image.new('RGB', (16, 12), (12 + index, 48, 80))
                image.paste((200 + shift, 120, 48), (0, 0, 8, 6))
                image.save(path)
                metadata = dict(job=key, source=review.v80, revision=revision,
                                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                size=list(image.size), seed=1, samples=4, recipe='fixture',
                                engine='CYCLES', device='CPU', blender='5.1.1')
                path.with_suffix('.json').write_text(json.dumps(metadata))
        review.publish('before', 'base', '-', *VIEWS)
        self.publish(VIEWS[:1])

    def publish(self, views):
        review.publish('after', 'satin', 'before', *views)

    def snapshot(self):
        return {p.relative_to(self.dest): p.read_bytes() if p.is_file() else None
                for p in self.dest.rglob('*')}

    def test_last_missing_pair_preserves_previous_gallery(self):
        old = self.snapshot()
        (self.src / 'before' / (VIEWS[-1] + '.png')).unlink()
        with self.assertRaises(FileNotFoundError):
            self.publish(VIEWS)
        self.assertEqual(self.snapshot(), old)
        review.verify()

    def test_identical_replay_then_extension(self):
        old = self.snapshot()
        self.publish(VIEWS[:1])
        self.assertEqual(self.snapshot(), old)
        self.publish(VIEWS)
        rows = json.loads((self.dest / 'after' / 'captures.json').read_text())
        self.assertEqual([r['job'] for r in rows], list(VIEWS))
        self.assertEqual([(r['changedPixels'], r['maxChange']) for r in rows], [(48, 8)] * 3)
        review.verify()

    def test_partial_replay_refused(self):
        self.publish(VIEWS)
        old = self.snapshot()
        with self.assertRaises(AssertionError):
            self.publish(VIEWS[:2])
        self.assertEqual(self.snapshot(), old)
        review.verify()

    def test_mismatched_blender_versions(self):
        old = self.snapshot()
        path = self.src / 'after' / (VIEWS[-1] + '.json')
        data = json.loads(path.read_text())
        data['blender'] = '5.0.0'
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(AssertionError, 'blender'):
            self.publish(VIEWS)
        self.assertEqual(self.snapshot(), old)
        manifest = self.dest / 'after' / 'captures.json'
        rows = json.loads(manifest.read_text())
        rows[0]['blender'] = '5.0.0'
        manifest.write_text(json.dumps(rows))
        with self.assertRaisesRegex(AssertionError, 'blender'):
            review.verify()

    def test_tampered_jpeg_refused_even_if_dimensions_match(self):
        jpg = self.dest / 'after' / (VIEWS[0] + '.jpg')
        Image.new('RGB', (16, 12), 'blue').save(jpg)
        old = self.snapshot()
        with self.assertRaises(AssertionError):
            review.verify()
        with self.assertRaises(AssertionError):
            self.publish(VIEWS)
        self.assertEqual(self.snapshot(), old)


if __name__ == '__main__':
    unittest.main()
