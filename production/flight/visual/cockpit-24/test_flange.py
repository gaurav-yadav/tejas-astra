"""V89 right-edge appearance. Check the original lid, tab and recessed wall."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'cockpit-19'),str(HERE)]
import flanks
import planes
import forms
import inner_flange as trim
sys.path.insert(0,str(HERE.parent/'cockpit-21'))
import test_keeper


class Flange(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=flanks.parts()[0]
        cls.kit=deepcopy(cls.before)
        cls.old=cls.before.parts[trim.PART]
        trim.apply(cls.kit)
        cls.new=cls.kit.parts[trim.PART]

    def test_keeps_rolled_edge_and_old_tab(self):
        self.assertEqual(self.kit.tiles(),self.before.tiles())
        for key,part in self.before.parts.items():
            study=self.kit.parts[key]
            for attr in ('vertices','faces','smooth','uvs','patches','solids'):
                old=getattr(part,attr)
                self.assertEqual(getattr(study,attr)[:len(old)],old)
        start,n,*_=self.old.solids[49]
        tab=max(p[0] for p in self.old.vertices[start:start+n])
        forward=np.array(self.new.vertices[len(self.old.vertices):])
        self.assertGreater(forward[:,0].min()-tab,1.2)
        self.assertLess(forward[:,0].max(),3240)
        # Stay behind the extant tongue's most inboard point.
        self.assertLess(forward[:,1].max(),max(p[1] for p in self.old.vertices[start:start+n]))
        with self.assertRaises(ValueError):
            trim.apply(self.kit)

    def test_panel_bevels_do_not_reverse(self):
        first=len(self.old.solids)
        for start,n,_,_ in self.new.solids[first:first+3]:
            rings=np.array(self.new.vertices[start:start+n]).reshape(4,8,3)
            # Work in +Y from the support up to the top face. Two opposing
            # bevels collided on an earlier very thin overlap plate.
            self.assertTrue((np.diff(rings[:,:,1],axis=0)>.1).all())
        self.assertEqual(planes.overlaps(self.new,min_mm2=.02),[])

    def test_solid_pairs(self):
        # A depth interval alone can overlap even if a screw misses the
        # plate entirely. Include the end caps of the closed lofts here.
        def facets(index):
            _,_,f,n=self.new.solids[index]
            triangles=[[face[0],face[j],face[j+1]]
                       for face in self.new.faces[f:f+n] for j in range(1,len(face)-1)]
            return np.asarray(self.new.vertices)[triangles]-(3200,-190,2265)
        pieces=[facets(i) for i in range(len(self.new.solids))]
        joins={(i,j) for j in range(len(self.old.solids),len(pieces)) for i in range(j)
               if test_keeper.crosses(pieces[i],pieces[j])}
        # 46 is the buried support. The 120 overlap there lies within
        # the backing plate. 48 takes the top return. 49 remains separate.
        self.assertEqual(joins,{(46,119),(48,119),(46,120),(119,120),(120,121),
                                (120,122),(121,123),(48,124),(119,124),(120,124)})

    def test_closed_and_attached_in_profile(self):
        extra=self.new.solids[len(self.old.solids):]
        self.assertEqual(len(extra),6)
        limits=[]
        for v,n,f,count in extra:
            xyz=self.new.vertices[v:v+n]
            faces=[[i-v for i in face] for face in self.new.faces[f:f+count]]
            self.assertGreater(forms.volume6(xyz,faces),0)
            limits.append((min(p[1] for p in xyz),max(p[1] for p in xyz)))
        for a,b in ((0,1),(1,2),(1,3),(2,4),(1,5)):
            self.assertLess(limits[b][0],limits[a][1])
            self.assertGreater(limits[b][1],limits[a][1])


if __name__=='__main__':
    unittest.main()
