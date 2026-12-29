"""In-memory art and camera tests. No Blender process required."""
from collections import Counter
import copy
import json
import sys
import unittest

import numpy as np

import station as model
import sightlines
import lineage
import station_views as views
import finish

sys.path.insert(0,str(model.HERE.parent/'cockpit-11'))
import rim_parts
import throttle


class StationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.control,cls.seat=model.build()
        cls.parts=model.controls.parts(cls.control,cls.seat)

    def test_assembly(self):
        self.assertCountEqual(self.parts,model.NAMES)
        self.assertEqual(len(self.parts),13)
        self.assertEqual(len(self.parts[model.POWER].solids),60)
        self.assertEqual(sum(len(p.solids) for p in self.parts.values()),436)
        self.assertEqual(sum(p.triangles() for p in self.parts.values()),59776)

    def test_closed_faces_and_uv(self):
        for key,shape in self.parts.items():
            with self.subTest(mesh=key):
                self.assertTrue(np.isfinite(shape.vertices).all())
                edges=Counter()
                for face,uv,_,_ in zip(shape.faces,shape.uvs,shape.patches,shape.smooth,strict=True):
                    self.assertEqual(len(set(face)),len(face))
                    self.assertEqual(len(face),len(uv))
                    self.assertTrue(all(-1e-6<=x<=1.000001 for p in uv for x in p))
                    edges.update(zip(face,face[1:]+face[:1]))
                self.assertTrue(all(n==1 and edges[j,i]==1 for (i,j),n in edges.items()))

    def test_palm_endpoints(self):
        stock=model.forms.Kit()
        throttle.build(stock)
        old=stock.parts['PowerGrip']
        new=self.parts[model.POWER]
        def shell(shape,index):
            v,n,_,_=shape.solids[index]
            return shape.vertices[v:v+n]
        # The base casting and the end courses at both grip ends are unchanged.
        self.assertEqual(shell(old,0),shell(new,0))
        self.assertEqual(shell(old,11)[:360],shell(new,11)[:360])
        self.assertEqual(shell(old,11)[-324:],shell(new,11)[-324:])

    def test_floor_and_height(self):
        for pair in ('ToePad','Footwell'):
            left,right=(self.control.parts[pair+'_'+s].vertices for s in 'LR')
            self.assertEqual(left,[(x,-y,z) for x,y,z in right])
        for side in 'LR':
            name='ToePad_'+side
            v=self.control.parts[name].vertices
            old=model.controls.revise()[0].parts[name].vertices
            self.assertGreater(max(p[2] for p in v),max(p[2] for p in old))

    def test_padding_and_boot(self):
        prior=model.controls.revise()[1]
        for k in model.LOWER:
            a,b=prior.parts[k],self.parts[k]
            self.assertEqual((a.faces,a.uvs,a.patches),(b.faces,b.uvs,b.patches))
            self.assertNotEqual(a.vertices,b.vertices)
            if k==model.supple.NAME:
                self.assertEqual(a.vertices[:3*64],b.vertices[:3*64])
                self.assertEqual(a.vertices[9*64:],b.vertices[9*64:])
            else:
                self.assertEqual(a.vertices[:-7*88],b.vertices[:-7*88])

    def test_study_limits(self):
        for fn,args in ((model.cheek_r.build,(model.forms.Kit(),16)),
                        (model.folded_pan.pad,(24,)),(model.supple.boot,(-1.,)),
                        (model.wells.build,(model.forms.Kit(),90)),
                        (model.wells.build,(model.forms.Kit(),58,26,float('nan')))):
            with self.assertRaises(ValueError):
                fn(*args)

    def test_no_new_uv_conflicts(self):
        rows=finish.layout()['C08']
        used=np.zeros((2048,2048),dtype=bool)
        for _,_,x,y,w,h in rows:
            box=used[y-9:y+h+9,x-9:x+w+9]
            self.assertEqual(box.shape,(h+18,w+18))
            self.assertFalse(box.any())
            box[:]=True
        self.assertTrue(self.control.tiles()<={(k,t) for k,t,*_ in rows})
        for key,tile,*_ in finish.coating.TILES:
            self.assertIn((key,tile),self.control.tiles())

    def test_markings_preserve_lamp(self):
        for _,tag,_,_,w,h in finish.coating.TILES:
            paint=finish.dial_print.mark if tag.startswith('dial') else finish.coating.paint
            blank=[np.zeros((h,w,3),np.uint8) for _ in range(2)]
            blank.extend(np.zeros((h,w),np.uint8) for _ in range(2))
            result=paint(tag,blank)
            self.assertFalse(result[2].any())
            self.assertTrue(np.all(result[1][:,:,0]==255))
            self.assertTrue(np.array_equal(result[0],paint(tag,blank)[0]))
            self.assertGreater(float(result[0].std()),1.)
            with self.assertRaises(ValueError):
                paint(tag,result)

    def test_view_rack(self):
        self.assertEqual(len(views.JOBS),72)
        self.assertEqual(set(views.JOBS),set(views.REPEAT)|set(views.NEW))
        self.assertEqual(len(set(views.JOBS)),len(views.JOBS))
        self.assertTrue(set(views.REPEAT)<=set(views.prior.JOBS))


class Projection(unittest.TestCase):
    # Image plane with a 50 pixel focal length. A point 0.2 units above
    # the axis on the front plane projects to row 40.
    camera=dict(pose=np.eye(4).tolist(),size=(100,100),lens=18.)

    @staticmethod
    def quad(y):
        return dict(v=[[-.5,y,-1.],[.5,y,-1.],[.5,y+.1,-1.],[-.5,y+.1,-1.]],
                    f=[[0,1,2],[0,2,3]])

    def test_vertical_spacing(self):
        for y,d in [(-.2,15.),(.16,-3.),(.1,0.)]:
            gap=sightlines.spacing(self.quad(.2),self.quad(y),self.camera)
            self.assertAlmostEqual(gap['gap_px'],d)
            self.assertAlmostEqual(gap['rocker_bottom'],40.)

    def test_offscreen_and_near_plane(self):
        for y in (-1.3,2.):
            with self.assertRaisesRegex(ValueError,'No shared'):
                sightlines.spacing(self.quad(.2),self.quad(y),self.camera)
        patch=self.quad(-.2)
        patch['v'][0][2]=.1
        with self.assertRaisesRegex(ValueError,'camera plane'):
            sightlines.outline(patch,self.camera)


class Lineage(unittest.TestCase):
    def setUp(self):
        self.records=[json.loads((model.PARENT.parent/f'cockpit-{i:02d}/manifest.json').read_text())
                      for i in (8,9,10,12,14)]

    def test_most_recent_part_wins(self):
        control,lower,interior=lineage.inventories(self.records,rim_parts)
        old,seat,cabin,v84,now=self.records
        self.assertEqual(lower['parts'][model.controls.hood.NAME],
                         v84['parts'][model.controls.hood.NAME])
        for name in model.LOWER:
            self.assertEqual(lower['parts'][name],now['parts'][name])
        self.assertEqual(interior['maps']['C09'],now['maps']['C09'])
        self.assertEqual(interior['parts'],cabin['parts'])
        self.assertEqual(control['maps'],now['maps']['C08'])
        self.assertEqual(lower['maps'],seat['maps'])

    def test_missing_or_mixed_parts(self):
        for what in ('parent','grip','cap','lamp','cloth'):
            trial=copy.deepcopy(self.records)
            last=trial[-1]
            if what=='parent':
                last['v83']='other'
            if what=='grip':
                last['parts'][model.POWER]['motion']='fixed'
            if what=='cap':
                trial[-2]['parts'].pop(model.controls.hood.NAME)
            if what=='lamp':
                last['maps']['C08']['tj_c08_light']='other'
            if what=='cloth':
                last['regions']['original']['C09']={}
            with self.assertRaises(ValueError):
                lineage.inventories(trial,rim_parts)


if __name__=='__main__':
    unittest.main()
