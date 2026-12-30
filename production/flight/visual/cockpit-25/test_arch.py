"""V90 retains the V89 atlas set and adds one separate moving surface."""
from copy import deepcopy
from unittest import TestCase,main
import json

import arch
import arch_views as views
import rim_parts


class Canopy(TestCase):
    def setUp(self):
        self.records=[json.loads((arch.PARENT.parent/f'cockpit-{i:02d}/manifest.json')
                                 .read_text(encoding='utf8')) for i in (8,9,10,12,14,17,19,21,23,25)]

    def test_inventory_identity(self):
        original=deepcopy(self.records)
        v89=arch.previous.resolve(self.records[:-1],rim_parts)
        v90=arch.resolve(self.records,rim_parts)
        self.assertEqual(v89,v90)
        self.assertEqual(original,self.records)
        for obj in v90:
            self.assertNotIn(arch.PART,obj['parts'])
            self.assertNotIn('ArchFixings',obj['parts'])

    def test_reject_wrong_owner_or_material(self):
        for path in (('v80',),('v89',),('v88',),('approval',),('controls_uv',),
                     ('maps','C09','tj_c09_surface'),('maps','C08','tj_c08_controls'),
                     ('parts',arch.PART,'motion'),('parts',arch.PART,'finishes',1),
                     ('parts',arch.PART,'parent'),('canopy','travel','overlaps'),
                     ('canopy','travel','samples'),('canopy','retained_shells')):
            with self.subTest(path=path),self.assertRaises(ValueError):
                altered=deepcopy(self.records[-1])
                data=altered
                for key in path[:-1]:
                    data=data[key]
                data[path[-1]]='invalid'
                arch.resolve([*self.records[:-1],altered],rim_parts)

    def test_reject_mixed_triangle_counts(self):
        altered=deepcopy(self.records[-1])
        altered['parts'][arch.PART]['new_triangles_after_bevel']=1894
        with self.assertRaises(ValueError):
            arch.resolve([*self.records[:-1],altered],rim_parts)

    def test_reject_misreported_base_and_evaluated_counts(self):
        for path in (('parts',arch.PART,'new_triangles_before_bevel'),
                     ('parts',arch.PART,'faces'),('triangles','after','parts','ArchFixings'),
                     ('triangles','before','parts','ArchFixings')):
            with self.subTest(path=path),self.assertRaises(ValueError):
                item=deepcopy(self.records[-1])
                row=item
                for k in path[:-1]:
                    row=row[k]
                row[path[-1]]+=1
                arch.resolve([*self.records[:-1],item],rim_parts)

    def test_reject_prior_liner(self):
        with self.assertRaises(ValueError):
            arch.surface([(0.,0.,0.)]*82)


class Coverage(TestCase):
    def test_shot_lists(self):
        self.assertEqual(len(views.JOBS),len(set(views.JOBS)))
        self.assertEqual(set(views.parent.JOBS)&set(views.JOBS),set(views.REPEAT))
        self.assertEqual((len(views.REPEAT),len(views.NEW)),(17,20))
        self.assertEqual(set(views.DETAIL)|{'A2','A3'},{k.split('.')[0] for k in views.NEW})
        self.assertEqual({views.DETAIL[k] for k in views.TRAVEL},{views.DETAIL['shut']})
        self.assertEqual([views.EXTERIOR[k][0] for k in views.TRAVEL],[1,44,73,126])
        self.assertEqual(views.SHARED['pilot'],views.parent.GROUPS['pilot'])
        for k in ('angleR','linerR','leftAlt','lap'):
            for light in ('day','night'):
                self.assertIn(k+'.'+light,views.JOBS)

    def test_inherited_high_views(self):
        if not views.R32.is_file():
            self.skipTest('optional R32 camera index absent')
        shots=views.poses()
        self.assertEqual(set(shots),{'A2','A3'})
        self.assertNotEqual(shots['A2']['transform'],shots['A3']['transform'])
        self.assertNotEqual(shots['A2']['lens_mm'],shots['A3']['lens_mm'])


if __name__=='__main__':
    main()
