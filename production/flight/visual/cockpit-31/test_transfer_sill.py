"""Check real V93 transfer inputs and reject stale receipts without opening Blender."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from sill_ends import digest
import transfer_sill as transfer

ROOT = Path(__file__).resolve().parents[4]
ART = ROOT/'production/evidence'


def read(folder, name='manifest'):
    return json.loads((ART/folder/(name+'.json')).read_text(encoding='utf8'))


class Receipt(unittest.TestCase):
    def setUp(self):
        self.base = SimpleNamespace(ROOT=ROOT, digest=digest)
        self.latest = read('cockpit-31')
        self.prior = read('cockpit-29')

    def test_signed_off_copy_and_parent(self):
        self.assertEqual(transfer.approved(self.base, self.latest, self.prior), transfer.V93)
        self.assertEqual(digest(ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V93.blend'), transfer.V93)

    def test_stale_receipt(self):
        for label in ('approval','v80','v92','aircraft_sha256','motion','sweep','packed_images'):
            with self.subTest(field=label):
                with self.assertRaises(ValueError):
                    transfer.approved(self.base, {**self.latest, label:None}, self.prior)

    def test_swapped_parent(self):
        prior = deepcopy(self.prior)
        prior['aircraft_sha256'] = prior['v91']
        with self.assertRaises(ValueError):
            transfer.approved(self.base, self.latest, prior)


if __name__ == '__main__':
    unittest.main()
