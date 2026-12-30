"""V92 Windows inventory, packed maps and matched sightline views."""
from copy import deepcopy
import json
from unittest import TestCase,main
from unittest.mock import patch

import deck_fit as spec
import rim_parts
import deck_views as views


class Transfer(TestCase):
    def setUp(self):
        self.records=[json.loads((spec.PARENT.parent/f'cockpit-{i:02d}/manifest.json')
                                 .read_text(encoding='utf8')) for i in (8,9,10,12,14,17,19,21,23,25,27,29)]
        self.now=self.records[-1]

    def test_source(self):
        parent=self.records[-2]
        self.assertEqual(spec.source(),parent)
        for key in ('aircraft_sha256','v90','approval'):
            with self.subTest(key=key),patch.object(spec,'PARENT') as root:
                (root/'manifest.json').read_text.return_value=json.dumps(parent|{key:'stale'})
                self.assertRaises(ValueError,spec.source)

    def test_windows_part_owners(self):
        original=deepcopy(self.records)
        control,lower,interior=spec.resolve(self.records,rim_parts)
        self.assertEqual(self.records,original)
        self.assertEqual(set(self.now['parts']),{'SM_TJ_In_SidePanel_L','SM_TJ_In_AftBank_R'})
        for table,base in zip((control,lower,interior),self.records[:3],strict=True):
            self.assertEqual(table['parts'].keys(),base['parts'].keys())
            self.assertEqual(table,dict(base,parts=table['parts'],maps=table['maps']))
        # Windows takes the lap tabs from the interior and the canopy separately.
        rows={spec.P+k:v for k,v in control['parts'].items()}|lower['parts']|interior['parts']
        expected={spec.P+k:v for k,v in self.records[0]['parts'].items()}
        for record in self.records[1:]:
            expected.update(record['parts'])
        del expected[spec.prior.prior.PART]
        self.assertEqual(len(rows),50)
        self.assertEqual(rows.keys(),expected.keys())
        for name,row in rows.items():
            # Both deck meshes retain the old counts.
            self.assertIs(row,expected[name],name)

    def test_windows_maps(self):
        control,lower,interior=spec.resolve(self.records,rim_parts)
        self.assertEqual(lower['maps'],interior['lower']['original'])
        maps=dict(interior['maps'],C08=control['maps'])
        self.assertEqual({k:len(v) for k,v in maps.items()},{'C08':4,'C09':2,'C10':2,'C11':2})
        self.assertEqual(maps,self.now['maps'])
        old=self.records[-2]['maps']
        self.assertEqual(maps['C08'],old['C08']|spec.PNG)
        self.assertEqual(maps,old|{'C08':maps['C08']})
        for sheet in self.now['maps'].values():
            for name in tuple(sheet):
                with self.subTest(map=name),patch.dict(sheet,{name:'0'*64}):
                    self.assertRaises(ValueError,spec.resolve,self.records,rim_parts)

    def test_reject_stale_parents(self):
        for version,parent in enumerate(self.records[:-1],81):
            with self.subTest(version=version),patch.dict(parent,aircraft_sha256='0'*64):
                self.assertRaises(ValueError,spec.resolve,self.records,rim_parts)
        keys=[f'v{i}' for i in range(80,92)]+['phase7','approval','curves','controls_uv','packed_images']
        for key in keys:
            with self.subTest(key=key),patch.dict(self.now,{key:'stale'}):
                self.assertRaises(ValueError,spec.resolve,self.records,rim_parts)
        with patch.dict(self.records[-2],aircraft_sha256='0'*64),patch.dict(self.now,v91='0'*64):
            self.assertRaises(ValueError,spec.resolve,self.records,rim_parts)

    def test_reject_missing_or_misassigned_parts(self):
        parts=self.now['parts']
        for name,row in parts.items():
            wrong='C09'
            for key,value in (('atlas',wrong),('motion','canopy')):
                with self.subTest(part=name,key=key),patch.dict(row,{key:value}):
                    self.assertRaises(ValueError,spec.resolve,self.records,rim_parts)
            remaining={k:v for k,v in parts.items() if k!=name}
            with self.subTest(missing=name),patch.dict(self.now,parts=remaining):
                self.assertRaises(ValueError,spec.resolve,self.records,rim_parts)


    def test_receipt_and_counts(self):
        for key,value in (('original',{}),('pixels',126**2),('rgb',{}),('tiles',[])):
            with self.subTest(key=key),patch.dict(self.now['regions'],{key:value}):
                self.assertRaises(ValueError,spec.resolve,self.records,rim_parts)
        for row in self.now['parts'].values():
            for key in ('vertices','faces','triangles','loops'):
                with self.subTest(key=key),patch.dict(row,{key:row[key]+1}):
                    self.assertRaises(ValueError,spec.resolve,self.records,rim_parts)


class Coverage(TestCase):
    def test_matched_views(self):
        self.assertEqual(len(views.JOBS),len(set(views.JOBS)))
        self.assertEqual(set(views.JOBS)&set(views.parent.JOBS),set(views.REPEAT))
        self.assertEqual((len(views.REPEAT),len(views.NEW)),(25,18))
        self.assertEqual(views.JOBS,views.REPEAT+views.NEW)
        self.assertEqual(views.JOBS,tuple(j for _,_,jobs in views.GROUPS.values() for j in jobs))
        self.assertEqual(set(views.DETAIL),{job.split('.')[0] for job in views.ADDITIONS})
        self.assertTrue({'mouldHi.day','mid.day','wallFull.day','keyRows.night'}<=set(views.NEW))
        self.assertIn('trackL.day',views.REPEAT)
        self.assertEqual({key.replace('.night','.day') for key in views.JOBS}-set(views.JOBS),set())
        self.assertTrue(set(views.NEW)-set(views.ADDITIONS)<=set(views.station.JOBS)|set(views.left.NEW))


if __name__=='__main__':
    main()
