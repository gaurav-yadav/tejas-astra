"""Read-only geometry, paint and storage checks for the V87 flank study."""
from collections import Counter
from pathlib import Path
from unittest import TestCase,main
import copy
import json
import numpy as np

import flanks as spec
from paint_flanks import pages,patch
import planes,compact,rim_parts


class Shapes(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old=spec.previous.parts()[0]
        cls.new=spec.parts()[0]
        cls.affected=spec.changes(cls.new)

    def test_preserve_existing_skins(self):
        self.assertEqual(self.new.parts.keys(),self.old.parts.keys())
        targeted=set()
        for name,shape in self.new.parts.items():
            prior=self.old.parts[name]
            for field in ('faces','vertices','uvs','smooth','patches','solids'):
                keep=getattr(prior,field)
                self.assertEqual(keep,getattr(shape,field)[:len(keep)],(name,field))
            if len(shape.solids)!=len(prior.solids):
                targeted.add(spec.P+name)
        self.assertEqual(targeted,set(spec.NAMES))
        self.assertEqual(sum(s.triangles() for s in self.new.parts.values())-
                         sum(s.triangles() for s in self.old.parts.values()),7306)

    def test_valid_closed_additions(self):
        for name,shape in self.affected.items():
            start=len(self.old.parts[name.removeprefix(spec.P)].solids)
            for i,n,k,m in shape.solids[start:]:
                faces=shape.faces[k:k+m]
                used={v for face in faces for v in face}
                edges=Counter((a,b) for face in faces for a,b in zip(face,face[1:]+face[:1]))
                self.assertEqual(used,set(range(i,i+n)))
                self.assertTrue(all(a!=b and count==edges[b,a]==1 for (a,b),count in edges.items()))
                self.assertEqual(len(used)-len(edges)//2+len(faces),2)
                self.assertGreater(spec.previous.station.forms.volume6(shape.vertices,faces),0)
                for face,uv in zip(faces,shape.uvs[k:k+m],strict=True):
                    self.assertEqual(len(face),len(uv))
                    self.assertTrue(all(0<=v<=1 for xy in uv for v in xy))
                    u,v=np.array(uv).T
                    self.assertGreater(abs(u@np.roll(v,1)-v@np.roll(u,1)),1.e-10)

    def test_no_new_planar_overlap(self):
        self.assertEqual(planes.overlaps(*self.old.parts.values()),
                         planes.overlaps(*self.new.parts.values()))

    def test_new_tiles_only_on_new_shells(self):
        for name,shape in self.affected.items():
            if name.endswith('SidePanel_L'):
                expect={'shank','barrel'}
            elif name.endswith('SidePanel_R'):
                expect=set()
            else:
                expect={'fold:'+name[-1],'lap:'+name[-1]}
            old=self.old.parts[name.removeprefix(spec.P)]
            added={tag for kind,tag in shape.patches[len(old.faces):]
                   if (kind,tag) not in self.old.tiles()}
            self.assertEqual(expect,added)

    def test_binding_guards(self):
        for fn in (spec.pale.apply,spec.cornerstep.apply):
            with self.assertRaises(ValueError):
                fn(copy.deepcopy(self.new))


class Paint(TestCase):
    def test_keep_coordinates(self):
        prior,layout=pages()
        self.assertEqual(layout[:len(prior['C08'])],prior['C08'])
        self.assertEqual(len(layout),68)
        altered=copy.deepcopy(prior)
        altered['C08'][0]=['panel','rail',24,9,80,540]
        with self.assertRaises(ValueError):
            spec.layout(altered)

    def test_pigment_and_footprint(self):
        maps={k:np.zeros((2048,2048) if k.endswith('height') else (2048,2048,3),'u1')
              for k in spec.FILES}
        prior=pages()[0]
        reserved,marks=patch(maps,prior)
        self.assertEqual(reserved.sum(),314952)
        self.assertEqual(set(marks),{tag for _,tag,*_ in spec.TILES})
        for sheet in maps.values():
            self.assertFalse(sheet[~reserved].any())
        for name in ('fold','lap'):
            self.assertNotEqual(marks[name+':L'],marks[name+':R'])
        rm=maps['tj_c08_rm']
        self.assertTrue((rm[reserved][:,0]==255).all())
        with self.assertRaises(ValueError):
            patch(maps,prior)

    def test_reject_unrelated_input(self):
        with self.assertRaises(ValueError):
            compact.table(Path(__file__))


class Transfer(TestCase):
    def setUp(self):
        self.records=[json.loads((spec.PARENT.parent/f'cockpit-{n:02d}/manifest.json')
                                 .read_text(encoding='utf8')) for n in (8,9,10,12,14,17,19)]

    def test_cumulative_record(self):
        base=copy.deepcopy(self.records)
        old_controls,lower,seat=spec.previous.resolve(self.records[:-1],rim_parts)
        controls,after,other=spec.resolve(self.records,rim_parts)
        self.assertEqual((after,other),(lower,seat))
        self.assertEqual(base,self.records)
        delta={spec.P+key for key,part in controls['parts'].items() if part!=old_controls['parts'][key]}
        self.assertEqual(delta,set(spec.NAMES))
        self.assertEqual(dict(other['maps'],C08=controls['maps']),base[-1]['maps'])

    def test_inconsistent_receipt(self):
        for path in (('v86',),('v82',),('maps','C08','tj_c08_light'),
                     ('maps','C09','tj_c09_seat'),('curves','middle'),
                     ('regions','rgb','tj_c08_rm'),('regions','pixels'),
                     ('parts',spec.NAMES[1],'motion'),('parts',spec.NAMES[0],'atlas')):
            with self.subTest(path=path),self.assertRaises(ValueError):
                record=copy.deepcopy(self.records[-1])
                key=record
                for name in path[:-1]:
                    key=key[name]
                key[path[-1]]='altered'
                spec.resolve(self.records[:-1]+[record],rim_parts)


if __name__=='__main__':
    main()
