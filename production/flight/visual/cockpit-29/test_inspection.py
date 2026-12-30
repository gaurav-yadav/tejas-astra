"""Exercise the V92 inspection receipt without rendering or publishing files."""
import json
import unittest
from copy import deepcopy
from unittest.mock import Mock, patch

import inspection as gallery


class Inspection(unittest.TestCase):
    def test_publish_and_recheck(self):
        books, files, extras = {}, {}, {}
        for n in range(17, 30, 2):
            path = gallery.OUT.parent/f'cockpit-{n}'
            files[path/'manifest.json'] = {'aircraft_sha256': str(n)}
            files[path/'captures.json'] = books[n] = dict(
                aircraft=dict(before=str(n-2), after=str(n)), prior_captures=str(n-2),
                render='renderer', study='study', pairs={})
        for n, _, rig, names in gallery.SOURCES:
            for job in names.split():
                settings = dict(view=job, size=[20, 10], pose=[0], lens=40, lights=[1], grip=[2])
                pair = books[n]['pairs'][job] = dict(
                    settings=settings, input=[0, 0], moving={'stick': [1]},
                    matched=gallery.fingerprint(settings), before={}, after={})
                if rig:
                    books[n][rig] = books[29][rig] = rig+' driver'
                    extras[job] = dict(pair, aircraft='29', views=books[n][rig], script='renderer',
                                       study='study', image='a'*64, seconds=1)
                    if rig == 'shared':
                        extras[job]['neutral'] = False
                else:
                    books[29]['pairs'][job] = pair

        def digest(path):
            return '29' if path == gallery.deck.MODEL else path.parent.name[-2:]

        details = Mock()
        details.glob.return_value = [gallery.DETAILS/(job+'.webp') for job in extras]
        with patch.multiple(gallery, read=files.__getitem__, sha=digest, DETAILS=details,
                            photo=Mock(), preview=Mock(return_value='b'*64)), \
             patch.object(gallery.c08, 'source', side_effect=lambda f, job, h, s: extras[job]) as source:
            result = gallery.receipt(gallery.deck.spec.ROOT/'.research')
            saved = files[gallery.RECORD] = json.loads(json.dumps(result))
            self.assertEqual({k for k, v in saved['pairs'].items() if 'supplement' in v}, set(extras))
            self.assertEqual(source.call_count, 14)
            source.side_effect = AssertionError('Raw capture requested on recheck')
            self.assertEqual(gallery.receipt(), saved)

            job = 'closeL.day'
            row = saved['pairs'][job]
            proof = row.pop('supplement')
            self.assertIs(proof['neutral'], False)
            with self.assertRaisesRegex(ValueError, 'missing V92'):
                gallery.receipt()
            for key in ('aircraft', 'script', 'views', 'study', 'neutral', 'matched', 'input', 'moving',
                        'pose', 'lens', 'lights', 'grip'):
                changed = row['supplement'] = deepcopy(proof)
                if key in changed['settings']:
                    changed['settings'][key] = 42
                    changed['matched'] = gallery.fingerprint(changed['settings'])
                else:
                    changed[key] = True
                with self.subTest(field=key), self.assertRaises(ValueError):
                    gallery.receipt()
            row['supplement'] = proof
            books[17]['pairs'][job]['matched'] = proof['matched'] = 'stale'
            with self.assertRaisesRegex(ValueError, 'original fingerprint'):
                gallery.receipt()

    def test_viewer_indexes(self):
        keys = [job for _, _, _, names in gallery.SOURCES for job in names.split()]
        plates = dict.fromkeys(keys, [86, 'left', 'right'])
        captions = dict.fromkeys(keys, ['Title', 'Description'])
        groups = [['First', keys[:2]], ['Second', keys[2:]]]

        def page(areas=groups, labels=captions):
            return (f'const groups = {json.dumps(areas)};\nconst plates = {json.dumps(plates)};\n'
                    f'const captions = {json.dumps(labels)};')

        gallery.check_page(page(), plates)
        for jobs in (keys[1:], keys+[keys[0]], keys[:-1]+[keys[0]], keys[:-1]+['unknown']):
            with self.assertRaises(ValueError):
                gallery.check_page(page([['Area', jobs]]), plates)
        for pair in ('ab', ['Title'], ['A', 'B', 'C'], [0, 'Text'], ['Title', '  ']):
            with self.subTest(caption=pair), self.assertRaises(ValueError):
                gallery.check_page(page(labels=captions | {keys[0]: pair}), plates)
        for name in ('plates', 'captions'):
            start = 'const '+name+' = {'
            duplicate = page().replace(start, start+'"lap.day": [], ')
            with self.assertRaisesRegex(ValueError, 'Duplicate'):
                gallery.check_page(duplicate, plates)
        for key in ('groups', 'captions'):
            with self.assertRaises(ValueError):
                gallery.check_page(page().replace('const '+key, 'const missing'), plates)
        captions.pop(keys[0])
        with self.assertRaisesRegex(ValueError, 'Caption coverage'):
            gallery.check_page(page(), plates)


if __name__ == '__main__':
    unittest.main()
