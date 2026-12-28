"""Numerical fixtures only. No aircraft images or scene access."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

from distance_compare import compare, measure


class Distances(unittest.TestCase):
    def setUp(self):
        self.full = np.zeros((24,32,3),np.uint8)
        self.full[...,0] = np.arange(32)
        self.full[...,1] = 255
        self.rect = (4,4,16,16)

    def test_noise_and_local_deltas(self):
        repeat = self.full.copy()
        repeat[...,1] -= 2
        distant = self.full.copy()
        distant[7:12,8:13,1] = 0
        distant[0,0,2] = 2
        distant[0,1,2] = 4
        result = measure(self.full,repeat,distant,self.rect)
        a,b = result['canopy'], result['rest']
        self.assertEqual(a['maximum'],255)
        self.assertEqual(a['noiseP99'],2)
        self.assertEqual(a['changedFraction'],25/144)
        self.assertEqual(a['aboveNoiseBox'],[8,7,13,12])
        self.assertEqual(a['coherent3x3']['maximum'],255)
        self.assertEqual(b['aboveNoise'],1)
        self.assertEqual(b['changed'],2)
        self.assertEqual(b['coherent3x3']['aboveNoise'],0)

    def test_no_boundary_bleed_or_impulse(self):
        other = self.full.copy()
        other[4:16,3:5,2] = 255  # Only one column on either side.
        other[9,9,2] = 255
        result = measure(self.full,self.full,other,self.rect)
        for zone in ['canopy','rest']:
            self.assertGreater(result[zone]['aboveNoise'],0)
            self.assertEqual(result[zone]['coherent3x3']['maximum'],0)
        self.assertTrue(result['identicalControls'])

    def test_local_control_and_unchanged(self):
        repeat = self.full.copy()
        repeat[1,1,2] = 200
        for other in [self.full, repeat]:
            result = measure(self.full,repeat,other,self.rect)
            self.assertEqual(result['rest']['noiseP99'],0)
            self.assertEqual(result['rest']['aboveNoise'],0)
            self.assertIsNone(result['rest']['aboveNoiseBox'])
            self.assertEqual(result['canopy']['changed'],0)
        tiny = self.full[:1,:2]
        self.assertIsNone(measure(tiny,tiny,tiny,(0,0,1,1))['rest']['coherent3x3'])

    def test_invalid(self):
        a = self.full
        for region in [None,(),(0,0,0,4),(4,0,2,1),(-1,0,3,2),(0,0,1,25),(0,0,32,24),(True,0,2,2)]:
            with self.assertRaises(ValueError):
                measure(a,a,a,region)
        for bad in [a[:-1],a[:0],a[:,:,0],a.astype(float),None]:
            with self.assertRaises(ValueError):
                measure(a,a,bad,self.rect)

    def test_png_and_cli(self):
        with TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            paths = [Path(tmp)/(k+'.png') for k in ('one','two','three')]
            for i,p in enumerate(paths):
                im = Image.fromarray(self.full)
                if i==1:
                    im = im.convert('RGBA')
                im.save(p)
            cmd = [sys.executable,'-B',Path(__file__).with_name('distance_compare.py'),*paths]
            r = subprocess.run(cmd+['--region','4','4','16','16'],capture_output=True, text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            result = json.loads(r.stdout)
            self.assertEqual(result['rest']['maximum'],0)
            self.assertEqual(len(result['sha256']['full']),64)
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
            with self.assertRaises(ValueError):
                compare(paths[0],paths[0],paths[2],self.rect)
            for mode in ('RGB','RGBA','L'):
                Image.new(mode,(32,24)).save(paths[-1])
                with self.assertRaises(ValueError):
                    compare(*paths,self.rect)
            paths[-1].write_bytes(b'')
            with self.assertRaises(ValueError):
                compare(*paths,self.rect)


if __name__ == '__main__':
    unittest.main()
