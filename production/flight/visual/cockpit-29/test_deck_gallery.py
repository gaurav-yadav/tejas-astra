"""Check that the left key comparison uses the same crop and grip as the audit."""
from copy import deepcopy
from unittest import TestCase,main

import deck_gallery as gallery


class KeyCameras(TestCase):
    @classmethod
    def setUpClass(cls):
        root=gallery.OUT.parent
        cls.proof=gallery.read(gallery.OUT/'manifest.json')['keys']
        cls.pairs=gallery.read(root/'cockpit-19/captures.json')['pairs']
        cls.pairs['trackL.day']=gallery.read(root/'cockpit-17/captures.json')['pairs']['trackL.day']

    def test_match_original_rigs(self):
        gallery.check_key_cameras(self.pairs,self.proof)
        for key in self.proof['views']:
            job=key+'.day'
            self.assertIn(job,gallery.SPEC)
            self.assertEqual(self.pairs[job]['settings']['size'][0],gallery.SPEC[job][0])

    def test_reject_stale_proof(self):
        for key in ('source_sha256','track_sha256'):
            with self.subTest(key=key),self.assertRaises(ValueError):
                gallery.check_key_cameras(self.pairs,self.proof|{key:'0'*64})
        partial=deepcopy(self.proof)
        partial['views'].pop('trackL')
        with self.assertRaises(ValueError):
            gallery.check_key_cameras(self.pairs,partial)

    def test_reject_different_rays_and_travel(self):
        original=self.pairs['mid.day']['settings']
        for key in ('pose','lens','frame','size','grip'):
            changed=deepcopy(original)
            if key in ('pose','grip'):
                changed[key][0][3]+=.001
            elif key=='size':
                changed[key][1]+=1
            else:
                changed[key]+=1
            with self.subTest(key=key),self.assertRaises(ValueError):
                gallery.check_key_cameras(self.pairs|{'mid.day':{'settings':changed}},self.proof)
        changed=original|{'grip':self.pairs['portFull.day']['settings']['grip']}
        with self.assertRaises(ValueError):
            gallery.check_key_cameras(self.pairs|{'mid.day':{'settings':changed}},self.proof)


if __name__=='__main__':
    main()
