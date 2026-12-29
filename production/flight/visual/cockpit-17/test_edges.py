"""Check scope of the V85 edits and closed UV shells independently of Blender."""
from collections import Counter
import copy
import json
import os
from pathlib import Path
import unittest

import numpy as np

import cabin_parts as spec
import rim_parts
import planes


class Frames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        kit,_,case,cloth=spec.parts()
        oldkit,_=spec.station.build()
        cls.kit,cls.case=kit,case
        cls.previous=spec.patches(oldkit,spec.upper.UpperSeat(),spec.base_soft())
        cls.new=spec.patches(kit,case,cloth)
        cls.unchanged={key:row for key,row in oldkit.parts.items()
                       if spec.station.forms.PREFIX+key not in spec.FITTINGS}

    def test_rebuild_guard(self):
        with self.assertRaises(ValueError):
            spec.returns.apply(self.kit)
        with self.assertRaises(ValueError):
            spec.casing.apply(self.case)
        with self.assertRaises(ValueError):
            spec.skirt.apply(self.kit)

    def test_fixed_edges(self):
        self.assertEqual(set(self.new),set(spec.MESHES))
        for key,old in self.unchanged.items():
            self.assertEqual(old.vertices,self.kit.parts[key].vertices)
        for key,row in self.new.items():
            old=self.previous[key]
            delta=348 if key in spec.PANELS else 616 if key in spec.HOUSINGS else 0
            self.assertEqual(row.triangles()-old.triangles(),delta)
            if key in spec.SOFT:
                self.assertEqual(row.faces,old.faces)
                self.assertEqual(row.patches,old.patches)
                indices=[j for j,(x,y) in enumerate(zip(row.uvs,old.uvs,strict=True)) if x!=y]
                if key in spec.PADS:
                    self.assertEqual(indices,[old.solids[0][3]-1])
                else:
                    self.assertEqual(indices,[])
                continue
            n=len(old.vertices)
            if key==spec.FITTINGS[-1]:
                before,after=map(np.asarray,(old.vertices,row.vertices))
                shift=before-after
                self.assertTrue(np.array_equal(shift[:,(0,2)],np.zeros((n,2))))
                start=old.solids[spec.skirt.SKIRT][0]
                changed=sorted(start+8*i+j for i in range(4) for j in (0,7))
                self.assertEqual(list(np.nonzero(shift[:,1])[0]),changed)
                np.testing.assert_allclose(shift[changed,1],spec.skirt.RECESS)
            elif key==spec.PANELS[0]:
                low=old.solids[17][0]+8
                high=old.solids[37][0]
                self.assertEqual(row.vertices[:low],old.vertices[:low])
                self.assertEqual(row.vertices[high:n],old.vertices[high:])
                before,after=(np.asarray(part.vertices[low:high]) for part in (old,row))
                self.assertTrue(np.array_equal(before[:,1],after[:,1]))
                self.assertLess(after[:,2].max(),before[:,2].max())
                for points in (before,after):
                    self.assertTrue(np.isfinite(points).all())
                np.testing.assert_allclose(np.linalg.norm(before-before[0],axis=1),
                                           np.linalg.norm(after-after[0],axis=1),atol=1e-8)
            else:
                self.assertEqual(row.vertices[:n],old.vertices)
            if key in spec.HOUSINGS:
                depths=np.abs(np.asarray(row.vertices[n:])[:,1])
                self.assertLess(depths.max(),240.)
                self.assertGreater(depths.min(),237.)

    def test_foam(self):
        for key in spec.SOFT:
            before=np.asarray(self.previous[key].vertices)
            after=np.asarray(self.new[key].vertices)
            fixed=(before[:,0]<=3020.) | (before[:,2]<=2270.)
            self.assertTrue(np.array_equal(before[fixed],after[fixed]),key)
            self.assertTrue(np.array_equal(before[:,0],after[:,0]),key)
            inward=np.abs(before[:,1])-np.abs(after[:,1])
            down=before[:,2]-after[:,2]
            self.assertTrue(0<=down.min() and 12<down.max()<30,key)
            self.assertTrue(0<=inward.min() and 2<inward.max()<11,key)
            # No inverted wall as the upper edge rolls down.
            if key in spec.PADS:
                count=self.new[key].solids[0][1]
                z=after[:count,2].reshape(-1,50)
                self.assertTrue(np.all(np.diff(z[:,6:15])>0),key)
                self.assertTrue(np.all(np.diff(z[:,36:45])<0),key)

    def test_visible_skirt_conflict(self):
        old=spec.station.build()[0]
        prior=planes.overlaps(*old.parts.values())
        problem=[hit for hit in prior if hit.same_facing]
        self.assertEqual(len(problem),1)
        self.assertEqual(problem[0].a,('AftBank_R',45,1162))
        self.assertEqual(problem[0].b,('AftBank_R',46,1188))
        self.assertAlmostEqual(problem[0].area_mm2,470.08,places=2)
        result=planes.overlaps(*self.kit.parts.values())
        self.assertEqual(result,[hit for hit in prior if not hit.same_facing])

    def test_manifold_shells(self):
        for key,part in self.new.items():
            with self.subTest(key=key):
                edges=Counter()
                for face,uv in zip(part.faces,part.uvs,strict=True):
                    self.assertTrue(len(face)==len(set(face))==len(uv))
                    self.assertTrue(all(-1e-6<=val<=1.000001 for point in uv for val in point))
                    edges.update(zip(face,face[1:]+face[:1]))
                self.assertTrue(all(n==1==edges[j,i] for (i,j),n in edges.items()))

    def test_case_pair(self):
        left,right=[np.asarray(self.new[name].vertices) for name in spec.HOUSINGS]
        np.testing.assert_allclose(left,right*(1,-1,1),atol=1e-8)


class Transfer(unittest.TestCase):
    def setUp(self):
        candidate=Path(os.environ.get('TEJAS_V86_RECEIPT',spec.PARENT.parent/'cockpit-17/manifest.json'))
        paths=[spec.PARENT.parent/f'cockpit-{n:02d}/manifest.json' for n in (8,9,10,12,14)]
        self.records=[json.loads(path.read_text('utf8')) for path in (*paths,candidate)]

    def test_latest_work(self):
        keep=copy.deepcopy(self.records)
        control,lower,interior=spec.resolve(self.records,rim_parts)
        saved=self.records[-1]
        self.assertEqual(self.records,keep)
        self.assertEqual(dict(interior['maps'],C08=control['maps']),saved['maps'])
        for key,part in saved['parts'].items():
            index=key.removeprefix(spec.station.forms.PREFIX)
            if key in spec.SOFT:
                value=lower['parts'][key]
            else:
                value=control['parts'][index] if key in spec.FITTINGS else interior['parts'][key]
            self.assertEqual(value,part)
        self.assertEqual(lower['maps'],self.records[1]['maps'])
        for key in spec.station.LOWER:
            self.assertEqual(lower['parts'][key],self.records[-2]['parts'][key])

    def test_mixed_records(self):
        for key in ('parent','return','role','lamp','piping','pigment','old','seat'):
            with self.subTest(key=key),self.assertRaises(ValueError):
                rows=copy.deepcopy(self.records)
                latest=rows[-1]
                if key=='parent':
                    latest['v85']='other'
                elif key=='return':
                    latest['parts'].pop(spec.PANELS[0])
                elif key=='role':
                    latest['parts'][spec.HOUSINGS[0]]['motion']='centre'
                elif key=='lamp':
                    latest['maps']['C08']['tj_c08_light']='other'
                elif key=='piping':
                    latest['curves']['middle']=1.
                elif key=='seat':
                    latest['parts'][spec.PADS[1]]['atlas']='C10'
                elif key=='pigment':
                    latest['maps']['C11']['tj_c11_trim']='other'
                else:
                    latest['regions']['sheets']['C09']['original']={}
                spec.resolve(rows,rim_parts)


if __name__=='__main__':
    unittest.main()
