"""V91 source geometry checks. No scene, renderer or atlas authoring needed."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'cockpit-23')]
import pad_edges
import recesses
import cameras
import forms
import planes
import test_keeper


WELLS = ('Footwell_L', 'Footwell_R')


def points(shape, index):
    start, n, _, _ = shape.solids[index]
    return np.asarray(shape.vertices[start:start+n])


def triangles(shape, index, diagonal=0):
    # Include the end caps. Roll the starting vertex to check both quad splits.
    _, _, start, n = shape.solids[index]
    fans = []
    for face in shape.faces[start:start+n]:
        loop = face[diagonal:] + face[:diagonal]
        fans.extend((loop[0], a, b) for a, b in zip(loop[1:], loop[2:]))
    return np.asarray(shape.vertices)[fans]


def local(xyz, sign):
    # C14 toe coordinates with positive u pointing away from the centre.
    a = np.radians(19.)
    s, c = np.sin(a), np.cos(a)
    offset = np.asarray(xyz) * (1, sign, 1) - (3386., 123., 2186.)
    return offset @ np.array(((0, s, -c), (1, 0, 0), (0, c, s)))


class PadEdges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kit, cls.lower = recesses.parts()
        cls.before = deepcopy(cls.kit)
        pad_edges.apply(cls.kit)

    def test_only_appends_to_wells(self):
        self.assertEqual(self.kit.parts.keys(), self.before.parts.keys())
        self.assertEqual(self.kit.tiles(), self.before.tiles())
        for name, old in self.before.parts.items():
            shape = self.kit.parts[name]
            if name not in WELLS:
                self.assertEqual(vars(shape), vars(old), name)
                continue
            self.assertEqual(shape.name, old.name)
            for field in ('vertices', 'faces', 'patches', 'uvs', 'smooth', 'solids'):
                saved = getattr(old, field)
                self.assertEqual(getattr(shape, field)[:len(saved)], saved, (name, field))
            self.assertEqual(len(shape.solids), len(old.solids) + 1)
            self.assertLessEqual(shape.triangles() - old.triangles(), 180)

    def test_preflight_both_sides(self):
        mixed = deepcopy(self.before)
        mixed.parts['Footwell_R'] = deepcopy(self.kit.parts['Footwell_R'])
        with self.assertRaises(ValueError):
            pad_edges.apply(mixed)
        self.assertEqual(vars(mixed.parts['Footwell_L']), vars(self.before.parts['Footwell_L']))

    def test_mirror(self):
        left, right = (self.kit.parts[k] for k in WELLS)
        v, _, f, _ = left.solids[-1]
        self.assertEqual(left.solids, right.solids)
        self.assertEqual(left.vertices[v:], [(x, -y, z) for x, y, z in right.vertices[v:]])
        self.assertEqual(left.patches[f:], right.patches[f:])
        for field in ('faces', 'uvs'):
            self.assertEqual(getattr(left, field)[f:],
                             [loop[::-1] for loop in getattr(right, field)[f:]])

    def test_closed_planar_and_printable(self):
        atlas = {(kind, tag): (x, y, w, h) for kind, tag, x, y, w, h in recesses.layout()}
        for name in WELLS:
            well = self.kit.parts[name]
            v, nv, f, nf = well.solids[-1]
            faces = well.faces[f:]
            self.assertEqual(len(faces), nf)
            # Nine intervening bands. Only the pilot-facing facet and the
            # two outer bevels form the soft highlight.
            smooth = [False]*3 + [True]*3 + [False]*3
            self.assertEqual(well.smooth[f:], [False] + smooth*9 + [False])
            edges = Counter((a, b) for loop in faces for a, b in zip(loop, loop[1:]+loop[:1]))
            self.assertEqual({a for a, b in edges}, set(range(v, v+nv)))
            self.assertTrue(all(a != b and edges[b, a] == 1 for a, b in edges))
            self.assertEqual(nv - len(edges)//2 + nf, 2)
            self.assertGreater(forms.volume6(well.vertices, faces), 0)
            for loop, uv, patch in zip(faces, well.uvs[f:], well.patches[f:], strict=True):
                p = np.asarray([well.vertices[k] for k in loop])
                sides = np.roll(p, -1, axis=0) - p
                normals = np.cross(sides, np.roll(sides, -1, axis=0))
                self.assertTrue((normals @ normals[0] > 1e-8).all())
                self.assertLess(abs((p-p[0]) @ normals[0]).max(), 1e-8)
                self.assertIn(patch, {('panel', None), ('frame', None), ('black', None)})
                self.assertEqual(len(loop), len(uv))
                x, y, w, h = atlas[patch]
                # Use the same half-texel inset and vertical flip as C08.
                pixels = np.asarray(uv) * (w-1, 1-h) + (x+.5, y+h-.5)
                self.assertTrue(((pixels >= (x+.5, y+.5)) &
                                 (pixels <= (x+w-.5, y+h-.5))).all())
                packed = (pixels / (2048., -2048.) + (0., 1.)).astype(np.float32)
                u, t = (packed[1:] - packed[0]).T
                self.assertGreater(abs(u[:-1]*t[1:] - t[:-1]*u[1:]).min(), 1e-14)

    def test_only_contacts_original_outer_tab(self):
        nearby = [*self.kit.parts.values(), *self.lower.parts.values()]
        for name, sign in zip(WELLS, (1, -1)):
            well = self.kit.parts[name]
            toe = self.kit.parts['ToePad_' + name[-1]]
            # The inherited bright detail already meets the rolled rim on a
            # common plane. Require exactly the same face pairs and areas.
            self.assertEqual(planes.overlaps(well, toe, min_mm2=0),
                             planes.overlaps(self.before.parts[name], toe, min_mm2=0))
            xyz = points(well, -1)
            rim = points(toe, 0)
            self.assertGreater((sign*xyz[:, 1]).min() - (sign*rim[:, 1]).max(), 1.)
            self.assertGreater(183. - (sign*xyz[:, 1]).max(), 1.)  # sidebox
            self.assertLess(xyz[:, 2].max(), rim[:, 2].max())
            for diagonal in (0, 1):
                profile = triangles(well, -1, diagonal)
                self.assertFalse(test_keeper.crosses(profile, profile))
                contacts = set()
                for shape in nearby:
                    for i in range(len(shape.solids)):
                        if shape is well and i == len(well.solids)-1:
                            continue
                        p = points(shape, i)
                        if (p.min(0) > xyz.max(0)).any() or (p.max(0) < xyz.min(0)).any():
                            continue
                        if test_keeper.crosses(profile, triangles(shape, i, diagonal)):
                            contacts.add((shape.name, i))
                self.assertEqual(contacts, {(name, 14)})
                # Demand a buried area, beyond a single corner touching.
                samples = [(u, v) for u in (49.5, 55.) for v in (16., 22.)]
                back, face = test_keeper.heights(local(profile, sign), samples)
                lo, hi = test_keeper.heights(local(triangles(well, 14, diagonal), sign), samples)
                self.assertTrue(((back > lo) & (face < hi) & (face-back > 5.)).all())

    def test_profile_from_seat_and_close_views(self):
        # Project onto the toe plane from the C08/C12/C14 eyes, in model mm.
        # This checks the source silhouettes only. Integrated shading and
        # occlusion under the front panel still need the saved aircraft.
        for name, sign in zip(WELLS, (1, -1)):
            well = self.kit.parts[name]
            toe = self.kit.parts['ToePad_' + name[-1]]
            eyes = (np.array(cameras.PILOT['lap'][0])*1000, (3021, 0, 2462),
                    (3235, sign*101, 2276), (3258, sign*78, 2252),
                    (3250, sign*41, 2240), (3152, -17, 2384), (3050, 46, 2353))
            for eye in eyes:
                e = local(eye, sign)

                def project(xyz):
                    delta = local(xyz, sign) - e
                    return e - delta * (e[2] / delta[..., 2:])

                profile = project(triangles(well, -1))
                rim = project(points(toe, 0))
                glint = max(project(points(well, k))[:, 1].max() for k in range(17, 21))
                self.assertGreater(profile[..., 1].min(), glint + .5)
                self.assertLess(profile[..., 1].max(), rim[:, 1].max())
                # A continuous span outside the pad, wider than the old tab.
                edge = rim[:, 0].max()
                rays = [(edge+u, v) for v in (35., 43., 56.) for u in np.arange(.5, 12.1, .5)]
                self.assertTrue(np.isfinite(test_keeper.heights(profile, rays)[1]).all(),
                                (name, eye))


if __name__ == '__main__':
    unittest.main()
