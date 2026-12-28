"""Run python -B -m unittest discover -s <directory containing this file>."""
import json
import unittest
from types import SimpleNamespace as Obj

from seat_adapter import check, validate

ROOT = 'TJ • Root'


def fixture():
    rows = {ROOT: dict(type='EMPTY'), 'Review • Eye': dict(type='CAMERA', parent=ROOT)}
    for part in ('CentreGrip GripCap GripCrown ThumbRest BootBand PowerGrip '
                 'Frame_left Frame_centre Frame_right').split():
        rows['SM_TJ_In_' + part] = dict(type='MESH', parent=ROOT)
    rows['SM_TJ_CabinGlassEdge'] = dict(type='MESH', parent=ROOT)
    for part, label in [('left', 'Display  /  optical cover'), ('centre', 'V21_Display_centre'),
                        ('right', 'V21_Display_right')]:
        rows['SM_TJ_In_Display_' + part] = dict(type='MESH', parent=ROOT, faces=1,
            slots=['H01 • Zone ' + label], vertices=4, usable_quad=True)
    for part, slot, expected in [('Standby_L', 3, 'Zone Study15_left'),
                                 ('Standby_R', 3, 'Zone Study15_right'),
                                 ('KeypadHousing', 5, 'Recessed LCD')]:
        rows['SM_TJ_In_' + part] = dict(type='MESH', parent=ROOT, faces=50,
            slots=[None]*slot + ['H01 • ' + expected], front=True)
    rows['H01 • Five split windows'] = dict(type='MESH', parent=ROOT, faces=2316,
        slots=[None]*3 + ['H01 • Opaque split window'], windows=[0, 1, 2, 3, 4])
    return json.loads(json.dumps(rows))


class Wiring(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(fixture())['required_objects'], 19)

    def test_reader(self):
        class Identity:
            def to_3x3(self):
                return self

            def __matmul__(self, value):
                return value

        objects = {}
        for name, row in fixture().items():
            obj = objects[name] = Obj(name=name, type=row['type'], parent=objects.get(row.get('parent')))
            if 'slots' not in row:
                continue
            obj.matrix_world = Identity()
            obj.material_slots = [Obj(material=Obj(name=m) if m else None) for m in row['slots']]
            faces = [Obj(material_index=len(row['slots'])-1, vertices=[0, 1, 2, 3],
                         center=Obj(y=.1798-.0163*i), normal=Obj(x=-1), area=1)
                     for i in row.get('windows', [0])]
            obj.data = Obj(polygons=faces, vertices=[Obj(co=(0, i//2, i%2)) for i in range(4)])
        scene = Obj(objects=objects)
        self.assertEqual(check(scene), validate(fixture()))
        objects['SM_TJ_In_Standby_L'].material_slots.reverse()
        with self.assertRaisesRegex(ValueError, 'Standby_L: slot 3'):
            check(scene)

    def test_missing_or_wrong(self):
        for name in fixture():
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                rows = fixture()
                del rows[name]
                validate(rows)

    def test_regressions(self):
        for name, key, bad in [('Review • Eye', 'type', 'EMPTY'),
                               ('SM_TJ_In_CentreGrip', 'parent', None),
                               ('SM_TJ_In_Display_left', 'vertices', 5),
                               ('SM_TJ_In_Display_right', 'usable_quad', False),
                               ('SM_TJ_In_Standby_L', 'front', False),
                               ('SM_TJ_In_Standby_R', 'faces', 0),
                               ('H01 • Five split windows', 'windows', [0, 1, 2, 3])]:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                rows = fixture()
                rows[name][key] = bad
                validate(rows)

    def test_slot_reorders(self):
        for name, row in fixture().items():
            if 'slots' in row:
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                    rows = fixture()
                    rows[name]['slots'].insert(0, 'other material')
                    validate(rows)
