"""In-memory C12/C13 geometry regression checks. No Blender session required."""
from collections import Counter
from math import cos, dist, hypot, inf, nan, radians, sin
import unittest

import controls
from controls import folds, forms, geometry, hood, pads
import consoles
import filters
import footwells


def edges(loop):
    return zip(loop, loop[1:] + loop[:1])


def area2(loop):
    return sum(u*y - v*x for (u, v), (x, y) in edges(loop))


def centre(shape, face):
    axes = zip(*(shape.vertices[i] for i in face))
    return tuple(sum(axis)/len(face) for axis in axes)


def islands(faces):
    """Group faces by shared vertex indices."""
    groups = []
    for face in faces:
        joined = set(face)
        for group in groups.copy():
            if not joined.isdisjoint(group):
                joined.update(group)
                groups.remove(group)
        groups.append(joined)
    return groups


def swatch(shape, tile):
    i = shape.patches.index(tile)
    return [shape.vertices[j] for j in shape.faces[i]], shape.uvs[i]


class RevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = forms.Kit()
        footwells.build(cls.base)
        consoles.build(cls.base)
        cls.v82 = geometry.Kit({})
        geometry.gaiter._boot(cls.v82.part(folds.NAME))
        geometry.handgrip._shell(cls.v82.part(hood.NAME))
        cls.control, cls.seat = controls.revise()
        cls.parts = controls.parts(cls.control, cls.seat)

    def test_replacement_names(self):
        paired = ('ToePad', 'Footwell', 'SidePanel')
        names = {f'SM_TJ_In_{key}_{side}' for key in paired for side in 'LR'}
        names.update(('SM_TJ_In_AftBank_R', 'SM_TJ_Cushion', 'SM_TJ_In_Boot', 'SM_TJ_In_GripCap'))
        self.assertEqual(self.parts.keys(), names)
        self.assertCountEqual(controls.NAMES, names)
        for kit in (self.control, self.seat):
            for name, shape in kit.parts.items():
                self.assertEqual(shape.name, name)

    def test_toe_rise_preserves_lower_roll(self):
        flat = forms.Kit()
        pads.build(flat, rise=0)
        angle = radians(19)  # C08 face rake, in root space
        for side in 'LR':
            key = 'ToePad_' + side
            old, new = self.base.parts[key], self.control.parts[key]
            self.assertEqual(vars(flat.parts[key]), vars(old))
            self.assertEqual(new.faces, old.faces)
            self.assertEqual(new.patches.count(('rubber', 'toe:' + side)), 1)
            for (x, y, z), point in zip(old.vertices, new.vertices, strict=True):
                rise = 11 if z > 2186 else 0
                target = (x + rise*sin(angle), y, z + rise*cos(angle))
                self.assertLess(dist(point, target), 1e-8, key)
            well = 'Footwell_' + side
            tile = ('darkmetal', 'heel:' + side)
            before, after = (swatch(kit.parts[well], tile)[0] for kit in (self.base, self.control))
            self.assertLess(max(p[2] for p in after), min(p[2] for p in before))

    def test_invalid_adjustments(self):
        for rise in (-1, inf, nan):
            self.assertRaises(ValueError, pads.build, forms.Kit(), rise)
        for amount in (-.01, 1.01, nan):
            self.assertRaises(ValueError, folds.boot, amount)

    def test_folds_stop_below_collar(self):
        old, new = self.v82.parts[folds.NAME], self.seat.parts[folds.NAME]
        self.assertEqual(vars(folds.boot(0)), vars(old))
        for key in ('faces', 'uvs', 'patches', 'smooth', 'solids'):
            self.assertEqual(getattr(new, key), getattr(old, key), key)
        n = len(old.faces[0])
        pairs = zip(old.vertices, new.vertices, strict=True)
        moved = {i // n for i, (p, q) in enumerate(pairs) if p != q}
        self.assertEqual(moved, set(range(3, 9)))  # Ring 9 buffers the collar.
        for side in (-1, 1):
            offsets = [dist(a, b) for a, b in zip(old.vertices, new.vertices) if side*a[1] > 0]
            self.assertGreater(max(offsets), 3, side)

    def test_v82_cap_retains_rim_and_crowns_only_the_back(self):
        old, new = self.v82.parts[hood.NAME], self.seat.parts[hood.NAME]
        first = len(old.faces) - 1
        self.assertEqual(len(new.solids), 1)
        self.assertEqual(new.vertices[:len(old.vertices)], old.vertices)
        for key in ('faces', 'uvs', 'patches', 'smooth'):
            self.assertEqual(getattr(new, key)[:first], getattr(old, key)[1:], key)
        self.assertTrue(all(new.smooth[first:]))
        self.assertEqual(set(new.patches[first:]), {old.patches[0]})
        self.assertAlmostEqual(sum(abs(area2(uv)) for uv in new.uvs[first:]), abs(area2(old.uvs[0])))
        # Signed rise from the old flat end along the C09 cap normal.
        origin = centre(old, old.faces[0])
        x0, _, z0 = origin
        rises = [.973*(x-x0) - .232*(z-z0) for x, _, z in new.vertices[len(old.vertices):]]
        self.assertGreater(min(rises), 0)
        self.assertGreaterEqual(len({round(h, 3) for h in rises}), 3)
        self.assertAlmostEqual(max(rises), 1.28, places=2)
        self.assertEqual(rises[-1], max(rises))
        self.assertAlmostEqual(dist(origin, new.vertices[-1]), 1.28, places=2)

    def test_throttle_end_and_left_return(self):
        old, new = (kit.parts['SidePanel_L'] for kit in (self.base, self.control))
        # Keep the flat end through the C08 console crosspiece.
        self.assertEqual([p for p in new.vertices if p[0] <= 3307.5],
                         [p for p in old.vertices if p[0] <= 3307.5])
        self.assertCountEqual([p for p in old.patches if p[1]], [p for p in new.patches if p[1]])
        light = ('black', 'group:LIGHT')
        self.assertEqual(swatch(new, light), swatch(old, light))
        display = ('black', 'group:DISPLAY')
        before, uv = swatch(old, display)
        after, revised_uv = swatch(new, display)
        self.assertEqual(revised_uv, uv)
        self.assertGreater(max(p[2] for p in after), max(p[2] for p in before))

    def test_panel_tiles_and_recessed_bank(self):
        tile, posts = filters.PATCH[:2], filters.TOGGLES[:2]
        self.assertEqual(self.control.tiles() - self.base.tiles(), {tile, posts})
        self.assertEqual(self.control.parts['AftBank_R'].patches.count(posts), 1)
        panel = self.control.parts['SidePanel_R']
        for group in ('group:INTEGRAL', 'group:LOCAL'):
            self.assertEqual(panel.patches.count(('black', group)), 1)
        shells = [panel.faces[f:f+n] for _, _, f, n in panel.solids if tile in panel.patches[f:f+n]]
        self.assertEqual(len(shells), 1)
        marked = [face for face, tag in zip(panel.faces, panel.patches) if tag == tile]
        panes = [face for face in marked if len(face) == 8]
        centres = {tuple(round(t, 4) for t in centre(panel, face)) for face in panes}
        self.assertEqual((len(panes), len(centres)), (15, 15))
        rows, columns, _ = zip(*centres)
        self.assertEqual((len(set(rows)), len(set(columns))), (5, 3))

        # Remove deck pitch and inset rake before comparing panes with their lips.
        depth = [z - (.065 + .44)*x for x, _, z in panel.vertices]
        glass = [depth[i] for face in panes for i in face]
        surround = [depth[i] for face in marked if len(face) != 8 for i in face]
        self.assertAlmostEqual(min(glass), max(glass))
        self.assertLess(max(glass), min(surround))
        # Below the top face the shell separates into its back and two wells.
        top = max(surround) - 1e-6
        groups = islands(face for face in shells[0] if max(depth[i] for i in face) < top)
        self.assertCountEqual([sum(p[0] in group for p in panes) for group in groups], [0, 10, 5])

    def test_closed_outward_shells(self):
        for name, shape in self.parts.items():
            self.assertTrue(shape.solids, name)
            end_v = end_f = 0
            for v, n, f, count in shape.solids:
                with self.subTest(part=name, first_face=f):
                    self.assertEqual((v, f), (end_v, end_f))
                    end_v, end_f = v+n, f+count
                    faces = shape.faces[f:end_f]
                    self.assertEqual(len(set(shape.vertices[v:end_v])), n)
                    self.assertEqual(len(islands(faces)), 1)
                    uses = Counter(e for face in faces for e in edges(face))
                    self.assertEqual({a for a, b in uses}, set(range(v, end_v)))
                    bad = [(a, b) for (a, b), k in uses.items() if k != 1 or uses[b, a] != 1]
                    self.assertFalse(bad, bad[:3])
                    self.assertEqual(n - len(uses)//2 + count, 2)
                    self.assertGreater(forms.volume6(shape.vertices, faces), 0)
            self.assertEqual((end_v, end_f), (len(shape.vertices), len(shape.faces)), name)

    def test_faces_and_local_uvs(self):
        for name, shape in self.parts.items():
            loops = zip(shape.faces, shape.uvs, shape.patches, shape.smooth, strict=True)
            for i, (face, uv, patch, _) in enumerate(loops):
                where = name, i, patch
                self.assertEqual(len(set(face)), len(face), where)
                x, y, z = zip(*(shape.vertices[j] for j in face))
                area = hypot(*(area2(list(zip(a, b))) for a, b in ((x, y), (y, z), (z, x))))
                self.assertTrue(1e-10 < area < inf, where)
                self.assertEqual(len(uv), len(face), where)
                self.assertTrue(all(0 <= t <= 1 for pair in uv for t in pair), where)
                self.assertGreater(abs(area2(uv)), 1e-12, where)


if __name__ == '__main__':
    unittest.main()
