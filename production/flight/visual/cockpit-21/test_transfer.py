"""V88 cumulative inventory, old tile ownership and review framing."""
from copy import deepcopy
import json
from unittest import TestCase,main

import vacant as spec
import rim_parts
import webbing_views as views


class Transfer(TestCase):
    def setUp(self):
        self.records=[json.loads((spec.PARENT.parent/f'cockpit-{i:02d}/manifest.json')
                                 .read_text(encoding='utf8')) for i in (8,9,10,12,14,17,19,21)]

    def test_transfer_keeps_distinct_owners(self):
        baseline=deepcopy(self.records)
        control,lower,interior=spec.prior.resolve(self.records[:-1],rim_parts)
        new,feet,seat=spec.resolve(self.records,rim_parts)
        self.assertEqual(self.records,baseline)
        self.assertEqual(control['parts'],new['parts'])
        current=baseline[-1]
        self.assertEqual(feet['parts'],dict(lower['parts'],**{spec.BOOT:current['parts'][spec.BOOT]}))
        self.assertEqual(seat['parts'],dict(interior['parts'],**{spec.TAB:current['parts'][spec.TAB]}))
        # The V85 boot and V88 boot share counts. Distinguish the source
        # object even when their inventories compare equal.
        self.assertIs(feet['parts'][spec.BOOT],self.records[-1]['parts'][spec.BOOT])
        self.assertIs(seat['parts'][spec.TAB],self.records[-1]['parts'][spec.TAB])
        self.assertNotEqual(feet['parts'][spec.TAB],seat['parts'][spec.TAB])
        self.assertEqual(lower['maps'],feet['maps'])
        self.assertEqual(dict(seat['maps'],C08=new['maps']),current['maps'])

    def test_reject_missing_pan_relief(self):
        for count in (0,-3):
            with self.subTest(count=count),self.assertRaises(ValueError):
                record=deepcopy(self.records[-1])
                record['regions']['sheets']['C09']['changed_channels']['pan'][1][0]=count
                spec.resolve(self.records[:-1]+[record],rim_parts)

    def test_reject_stale_or_inconsistent_version(self):
        for path in (('v87',),('v81',),('maps','C08','tj_c08_height'),
                     ('maps','C09','tj_c09_surface'),('regions','sheets','C08','pixels','tj_c08_rm'),
                     ('regions','sheets','C09','changed_channels','pan',1,2),
                     ('regions','sheets','C08','changed_channels','toe:L',1,0),
                     ('parts',spec.TAB,'motion'),('parts',spec.BOOT,'atlas')):
            with self.subTest(path=path),self.assertRaises(ValueError):
                record=deepcopy(self.records[-1])
                key=record
                for name in path[:-1]:
                    key=key[name]
                key[path[-1]]=1 if isinstance(path[-1],int) else 'stale'
                spec.resolve(self.records[:-1]+[record],rim_parts)


class Coverage(TestCase):
    def test_review_groups(self):
        self.assertEqual(len(views.JOBS),len(set(views.JOBS)))
        self.assertEqual(set(views.parent.JOBS)&set(views.JOBS),set(views.REPEAT))
        self.assertEqual(len(views.REPEAT),17)
        self.assertEqual(len(views.NEW),30)
        self.assertEqual(views.SHARED['pilot'],views.parent.GROUPS['pilot'])
        self.assertTrue(set(views.study.STICK)<=set(j.split('.')[0] for j in views.JOBS))
        for v in views.STRIPS:
            self.assertIn(v+'.day',views.JOBS)
            self.assertIn(v+'.graze',views.ADDITIONS)
            self.assertIn(v,views.DETAIL)


if __name__=='__main__':
    main()
