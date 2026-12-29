"""In-memory checks for the C08 visual controls and their atlas layout."""
from collections import Counter
from itertools import combinations
import unittest

import numpy as np

import atlas
import forms


class ControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kit = forms.controls()

    def test_closed_outward_solids(self):
        for name, shape in self.kit.parts.items():
            vertices = np.asarray(shape.vertices)
            self.assertTrue(np.isfinite(vertices).all(), name)
            end_v = end_f = 0
            for v, nv, f, nf in shape.solids:
                with self.subTest(part=name, first_face=f):
                    self.assertEqual((v, f), (end_v, end_f))
                    end_v, end_f = v + nv, f + nf
                    faces = shape.faces[f:end_f]
                    edges = Counter()
                    triangles = []
                    for face in faces:
                        self.assertGreaterEqual(len(face), 3)
                        self.assertEqual(len(set(face)), len(face))
                        edges.update(zip(face, face[1:] + face[:1]))
                        triangles.extend((face[0], i, j) for i, j in zip(face[1:], face[2:]))
                    self.assertEqual({i for i, j in edges}, set(range(v, end_v)))
                    # Every edge must occur exactly once in each direction.
                    bad = [e for e, n in edges.items() if n != 1 or edges[e[::-1]] != 1]
                    self.assertFalse(bad, bad[:5])

                    # Independent signed volume, translated close to the origin.
                    a, b, c = (vertices[triangles] - vertices[v]).transpose(1, 0, 2)
                    normals = np.cross(b - a, c - a)
                    self.assertTrue((np.linalg.norm(normals, axis=1) > 1e-10).all())
                    self.assertGreater((a * normals).sum(), 0)
            self.assertEqual((end_v, end_f), (len(vertices), len(shape.faces)), name)

    def test_face_data_and_local_uvs(self):
        for name, shape in self.kit.parts.items():
            for field in (shape.patches, shape.smooth, shape.uvs):
                self.assertEqual(len(field), len(shape.faces), name)
            for i, (face, loop) in enumerate(zip(shape.faces, shape.uvs)):
                with self.subTest(part=name, face=i):
                    self.assertEqual(len(loop), len(face))
                    self.assertTrue(all(0 <= u <= 1 and 0 <= v <= 1 for u, v in loop))
                    area2 = sum(u*y - v*x for (u, v), (x, y) in zip(loop, loop[1:] + loop[:1]))
                    self.assertGreater(abs(area2), 1e-12)

    def test_reflected_loft_keeps_cap_uvs_and_side_smoothing(self):
        for smooth in (False, True):
            with self.subTest(smooth=smooth):
                part = forms.Kit().part('PowerGrip', lambda x, y, z: (x, -y, z))
                rings = [[(0, 0, z), (1, 0, z), (1, 1, z), (0, 1, z)] for z in (0, 1)]
                part.rows(rings, 'rubber', smooth=smooth, tile='toe:L', side_tile='palm')
                shape = part.shape
                for i, face in enumerate(shape.faces):
                    points = [shape.vertices[j] for j in face]
                    levels = {z for x, y, z in points}
                    side = len(levels) > 1
                    self.assertEqual(shape.smooth[i], smooth and side)
                    mark = 'palm' if side else ('toe:L' if levels == {1} else None)
                    self.assertEqual(shape.patches[i], ('rubber', mark))
                    if not side:
                        self.assertEqual(shape.uvs[i], [(x, -y) for x, y, z in points])

    def test_station_placement_and_contact_tiles(self):
        parts = self.kit.parts
        marks = {name: {tag for _, tag in s.patches} for name, s in parts.items()}
        for side, sign in (('L', 1), ('R', -1)):
            for base in ('AftBank', 'SidePanel', 'RailInsert', 'Footwell', 'ToePad'):
                name = base + '_' + side
                self.assertGreater(min(sign*y for x, y, z in parts[name].vertices), 0, name)
            self.assertIn('toe:' + side, marks['ToePad_' + side])
            self.assertIn('heel:' + side, marks['Footwell_' + side])
        self.assertNotEqual(marks['SidePanel_L'], marks['SidePanel_R'])
        self.assertGreater(min(y for x, y, z in parts['PowerGrip'].vertices), 0)
        self.assertIn('palm', marks['PowerGrip'])
        self.assertIn('rail', marks['AftBank_L'])
        self.assertNotIn('rail', marks['PowerGrip'])
        self.assertNotIn('palm', marks['AftBank_L'])

    def test_atlas_covers_faces_with_independent_gutters(self):
        used = {patch for shape in self.kit.parts.values() for patch in shape.patches}
        layout = atlas.pack(self.kit.tiles())
        self.assertCountEqual([(row[0], row[1]) for row in layout], used)
        pad = atlas.PAD
        self.assertGreater(pad, 0)
        boxes = {}
        for kind, tag, x, y, w, h in layout:
            self.assertIn(kind, atlas.SWATCH)
            self.assertEqual((w, h), atlas.dimensions(kind, tag))
            self.assertGreater(min(w, h), 0)
            self.assertGreaterEqual(min(x, y), pad)
            self.assertLessEqual(max(x + w, y + h) + pad, atlas.SIZE)
            boxes[kind, tag] = (x - pad, y - pad, x + w + pad, y + h + pad)
        for first, second in combinations(boxes, 2):
            l, t, r, b = boxes[first]
            x, y, right, bottom = boxes[second]
            self.assertTrue(r <= x or right <= l or b <= y or bottom <= t, (first, second))
