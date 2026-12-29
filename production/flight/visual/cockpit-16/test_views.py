"""Validate both rear views independently of pair metadata and local image files."""
import copy
import unittest

import compare


class RearCameraTests(unittest.TestCase):
    def camera(self,side):
        # 129 degrees toward a shoulder, down 25 degrees. The two horizontal
        # components change sign when looking over the opposite shoulder.
        return dict(lens=17.68855095,
                    pose=[[side*.77714596,-.26596224,.57035792,2.875],
                          [.62932039,side*.32844,-side*.70433,0.],
                          [0.,.90630779,.42261826,2.39],[0.,0.,0.,1.]])

    def test_both_shoulders(self):
        for side,sign in (('L',1),('R',-1)):
            job='lookOver'+side
            good=self.camera(sign)
            compare.oriented(job,good)
            for key in ('x','y','z','roll','lens','side'):
                with self.subTest(camera=job,field=key):
                    bad=copy.deepcopy(good)
                    if key=='lens':
                        bad[key]+=.35
                    elif key=='roll':
                        bad['pose'][2][0]+=.05
                    elif key=='side':
                        bad=self.camera(-sign)
                    else:
                        bad['pose']['xyz'.index(key)][3]+=.01
                    with self.assertRaises(ValueError):
                        compare.oriented(job,bad)


if __name__=='__main__':
    unittest.main()
