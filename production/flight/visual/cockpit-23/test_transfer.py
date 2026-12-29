"""Verify the four narrow changes without losing V88 seat or paint ownership."""
from copy import deepcopy
import json
from unittest import TestCase,main

import recesses as spec
import rim_parts
import relief_views as views


class Transfer(TestCase):
    def setUp(self):
        self.records=[json.loads((spec.PARENT.parent/f'cockpit-{i:02d}/manifest.json')
                                 .read_text(encoding='utf8')) for i in (8,9,10,12,14,17,19,21,23)]

    def test_only_existing_control_records_are_replaced(self):
        untouched=deepcopy(self.records)
        prior,lower,interior=spec.previous.resolve(self.records[:-1],rim_parts)
        control,feet,seat=spec.resolve(self.records,rim_parts)
        self.assertEqual(self.records,untouched)
        self.assertEqual(lower,feet)
        self.assertEqual(interior,seat)
        self.assertEqual(control.keys(),prior.keys())
        self.assertEqual(control['parts'].keys(),prior['parts'].keys())
        for name,part in control['parts'].items():
            old=prior['parts'][name]
            key=spec.P+name
            if key not in spec.NAMES:
                self.assertIs(part,old)
            else:
                self.assertIs(part,self.records[-1]['parts'][key])
                self.assertGreater(part['shells'],old['shells'])
        self.assertIs(feet['parts'][spec.previous.BOOT],
                      self.records[-2]['parts'][spec.previous.BOOT])
        self.assertIs(seat['parts'][spec.previous.TAB],
                      self.records[-2]['parts'][spec.previous.TAB])
        self.assertEqual(dict(seat['maps'],C08=control['maps']),self.records[-1]['maps'])

    def test_reject_bad_parent_and_material_assignment(self):
        for path in (('v88',),('v87',),('v80',),('phase7',),('approval',),('controls_uv',),
                     ('maps','C08','tj_c08_height'),('maps','C09','tj_c09_surface'),
                     ('parts',spec.NAMES[1],'motion'),('parts',spec.NAMES[3],'atlas')):
            with self.subTest(path=path),self.assertRaises(ValueError):
                item=deepcopy(self.records[-1])
                row=item
                for step in path[:-1]:
                    row=row[step]
                row[path[-1]]='stale'
                spec.resolve(self.records[:-1]+[item],rim_parts)

    def test_reject_matching_but_unapproved_ancestry(self):
        for record in self.records:
            record['approval']='0'*40
        with self.assertRaisesRegex(ValueError,'approved Phase 7 appearance'):
            spec.resolve(self.records,rim_parts)

    def test_no_silent_fallback_to_a_prior_revision(self):
        for key in spec.NAMES:
            with self.subTest(key=key),self.assertRaises(ValueError):
                item=deepcopy(self.records[-1])
                del item['parts'][key]
                spec.resolve(self.records[:-1]+[item],rim_parts)

    def test_uvs_cover_new_forms_without_new_print(self):
        controls,_=spec.parts()
        self.assertEqual(len(spec.layout()),68)
        # The sheet also holds eleven other swatches for adjoining groups.
        self.assertEqual(controls.tiles(),spec.previous.prior.parts()[0].tiles())
        self.assertEqual(len(controls.tiles()),57)
        self.assertLessEqual(controls.tiles(),{tuple(row[:2]) for row in spec.layout()})
        for key,shape in spec.changes(controls).items():
            row=self.records[-1]['parts'][key]
            self.assertEqual(len(shape.vertices),row['vertices'])
            self.assertEqual(len(shape.solids),row['shells'])
            self.assertEqual(len(shape.faces),row['faces'])
            self.assertEqual(sum(map(len,shape.faces)),row['loops'])


class Coverage(TestCase):
    def test_paired_cameras(self):
        self.assertEqual(len(views.JOBS),len(set(views.JOBS)))
        self.assertEqual(set(views.parent.JOBS)&set(views.JOBS),set(views.REPEAT))
        self.assertEqual((len(views.REPEAT),len(views.NEW)),(26,19))
        self.assertEqual(views.SHARED['pilot'],views.parent.GROUPS['pilot'])
        self.assertEqual(set(k.split('.')[0] for k in views.ADDITIONS),set(views.DETAIL))
        for v in ('denseR','keyRows','bank','starboardBank'):
            for light in ('day','night'):
                self.assertIn(v+'.'+light,views.JOBS)
        self.assertIn('bank.rake',views.NEW)
        self.assertIn('feet.rake',views.REPEAT)


if __name__=='__main__':
    main()
