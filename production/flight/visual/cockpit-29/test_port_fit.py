"""V92 left fitting and key probes, in memory.

Run with .venv/bin/python -B production/flight/visual/cockpit-29/test_port_fit.py.
"""
from copy import deepcopy
import json
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

import deck_fit as spec
import port_fit
import forms
import throttle
from test_keeper import crosses, heights

# Only use the NumPy target generator and comparison logic. No scene API.
with patch.dict(sys.modules, bpy=SimpleNamespace(),
                mathutils=SimpleNamespace(Matrix=None, Vector=np.asarray)):
    import key_view


LEFT = 'SidePanel_L'
STEM, BARREL, RIM, SLOT, WASHER = range(82, 87)


def triangles(side, solid, diagonal):
    """Split side quads either way. Fan the notched stem caps from inside."""
    _, _, start, count = side.solids[solid]
    xyz = np.asarray(side.vertices)
    result = []
    for face in side.faces[start:start+count]:
        loop = xyz[list(face)]
        if len(face) == 4:
            a, b, c, d = np.roll(loop, diagonal, axis=0)
            result.extend(((a, b, c), (c, d, a)))
        else:
            centre = loop.mean(0)
            result.extend((centre, a, b) for a, b in zip(loop, np.roll(loop, -1, axis=0)))
    return np.asarray(result)


def key_masks(old, new, grip, targets, cameras):
    """Project the two fittings and the moving grip. Other blockers need the saved trial."""
    labels, _, samples = zip(*targets)
    fittings = [np.vstack([triangles(side, i, 0) for i in range(STEM, WASHER+1)]) * .001
                for side in (old, new)]
    handle = np.vstack([triangles(grip, i, 0) for i in range(len(grip.solids))]) * .001
    idle = np.asarray(cameras['wallL.day']['settings']['grip'])[:3, 3]
    masks = ({}, {})
    for view in key_view.VIEWS:
        camera = cameras[view+'.day']['settings']
        pose = np.asarray(camera['pose'])
        eye = pose[:3, 3] + (0., 0., .266)  # parked root translation
        width, height = camera['size']
        focal = camera['lens'] * width / 36.

        def project(points):
            local = (points - eye) @ pose[:3, :3]
            # Reciprocal depth interpolates linearly in the projected triangle.
            return np.column_stack((local[:, :2]*focal, np.ones(len(local)))) / -local[:, 2:]

        keys = project(samples)
        inside = (np.abs(keys[:, :2]) < (width/2, height/2)).all(1) & (keys[:, 2] > 0)

        def nearest(surface):
            projected = project(surface.reshape(-1, 3)).reshape(surface.shape)
            return heights(projected, keys[:, :2])[1]

        # Use the same recorded grip position on both sides of the comparison.
        offset = np.asarray(camera['grip'])[:3, 3] - idle
        grip_depth = nearest(handle + offset)
        tags = ('face', key_view.POWER, 'upright')
        for result, fitting in zip(masks, fittings, strict=True):
            first = np.argmax((keys[:, 2], grip_depth, nearest(fitting)), axis=0)
            result[view] = {labels[i]: tags[first[i]] for i in np.flatnonzero(inside)}
    return masks


class PortFit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = spec.prior.parts()[0]
        cls.kit = deepcopy(cls.parent)
        port_fit.adjust(cls.kit)
        cls.old = cls.parent.parts[LEFT]
        cls.new = cls.kit.parts[LEFT]
        cls.before, cls.after = (np.asarray(s.vertices) for s in (cls.old, cls.new))

    def test_only_upper_fitting_moves_and_uvs_stay_registered(self):
        self.assertEqual(self.parent.parts.keys(), self.kit.parts.keys())
        self.assertEqual(self.parent.tiles(), self.kit.tiles())
        for name, part in self.parent.parts.items():
            if name != LEFT:
                self.assertEqual(vars(self.kit.parts[name]), vars(part), name)
        for field in ('name', 'faces', 'solids', 'patches', 'uvs', 'smooth'):
            self.assertEqual(getattr(self.old, field), getattr(self.new, field), field)
        self.assertEqual(vars(spec.parts()[0].parts[LEFT]), vars(self.new))
        # Foot, gasket, screw and the first three 16-point stem rings are fixed.
        fixed = self.old.vertices[:4800]
        self.assertEqual([port_fit.point(i, p) for i, p in enumerate(fixed)], fixed)
        changed = np.flatnonzero((self.after != self.before).any(1))
        np.testing.assert_array_equal(changed, np.arange(4800 + 3*16, 5728))

    def test_stem_travel_clamps_and_keeps_each_section_intact(self):
        for z, phase in ((2275., 0.), (2281., 0.), (2290.9, .15625), (2300.8, .5),
                         (2310.7, .84375), (2320.6, 1.), (2329.4, 1.)):
            self.assertAlmostEqual(port_fit.centreline(z), phase)
        rings = self.before[4800:4992].reshape(-1, 16, 3)
        phases = np.array([port_fit.centreline(r[0, 2]) for r in rings])
        self.assertTrue((np.diff(phases[2:10]) > 0).all())
        expected = rings + phases[:, None, None] * (22., 5., 1.)
        np.testing.assert_allclose(self.after[4800:4992], expected.reshape(-1, 3), rtol=0, atol=1e-9)

    def test_rolled_end_shortens_only_past_band(self):
        # Measure the three coaxial pieces relative to their original inclined axis.
        axis = np.array((-.094, -1., .047))
        origin = np.array((3316.57, 262.7, 2330.6))
        for solid, width in ((BARREL, 20), (RIM, 16), (SLOT, 12)):
            start, n, _, _ = self.old.solids[solid]
            old, new = (v[start:start+n].reshape(-1, width, 3) for v in (self.before, self.after))
            h = origin[1] - old[:, 0, 1:2]
            reach = h - .16 * np.maximum(0., h-4.)
            centre = origin + (22., 5., 1.) + reach*axis
            np.testing.assert_allclose(new.mean(1), centre, rtol=0, atol=1e-9)
            np.testing.assert_allclose(new-centre[:, None], .96*(old-old.mean(1)[:, None]), atol=1e-9)
        self.assertAlmostEqual(self.after[5592:5688, 1].min(), 237.3954)

    def test_washer_is_rigid_and_follows_the_sloping_stem(self):
        old, new = self.before[5688:], self.after[5688:]

        def distances(p):
            return np.linalg.norm(p[:, None] - p, axis=2)

        np.testing.assert_allclose(distances(new), distances(old), rtol=0, atol=1e-9)
        rings = new.reshape(4, 10, 3).mean(1)

        # Ring 1 is the pivot. The washer axis must be normal to the stem
        # in the XZ plane, including the slight original rearward lean.
        def stem(dz):
            return np.array(port_fit.point(4800, (3317.9-.04*dz, 262., 2311.2+dz)))

        np.testing.assert_allclose(rings[1], stem(0.), rtol=0, atol=1e-9)
        tangent = (stem(.001)-stem(-.001)) / .002
        axis = rings[0]-rings[-1]
        self.assertAlmostEqual(axis @ tangent, 0., places=7)
        self.assertTrue(axis[0] > 0 and axis[2] < 0)
        np.testing.assert_allclose(new[0]-new[5], (0., 3., 0.), atol=1e-9)

    def test_contacts_with_the_foot_and_neighboring_meshes(self):
        intended = {STEM: {79, 80, BARREL, WASHER}, BARREL: {STEM, RIM},
                    RIM: {BARREL, SLOT}, SLOT: {RIM}, WASHER: {STEM}}
        for diagonal in (0, 1):
            for solid, neighbors in intended.items():
                surface = triangles(self.new, solid, diagonal)
                self.assertFalse(crosses(surface, surface), (solid, diagonal))
                lo, hi = surface.min((0, 1)), surface.max((0, 1))
                contacts = set()
                for part in self.kit.parts.values():
                    for i, (start, n, _, _) in enumerate(part.solids):
                        if part is self.new and i == solid:
                            continue
                        p = np.asarray(part.vertices[start:start+n])
                        if (p.min(0) > hi).any() or (p.max(0) < lo).any():
                            continue
                        if crosses(surface, triangles(part, i, diagonal)):
                            contacts.add((part.name, i))
                self.assertEqual(contacts, {(LEFT, i) for i in neighbors}, (solid, diagonal))
        for _, _, start, count in self.new.solids[STEM:]:
            self.assertGreater(forms.volume6(self.new.vertices, self.new.faces[start:start+count]), 0)

    def test_clear_for_entire_grip_travel(self):
        # The grip translates only in +X. Its full-travel bound covers every intermediate pose.
        travel = spec.source()['throttle']['travel_model_mm']
        self.assertEqual(travel, throttle.TRAVEL_MM)
        limit = max(x for x, _, _ in self.kit.parts['PowerGrip'].vertices) + travel
        old, new = (v[4800:, 0].min()-limit for v in (self.before, self.after))
        self.assertGreater(new, old)
        self.assertGreater(new, 25.)

    def test_stale_shape_and_repeat_fail_before_writing(self):
        for case in ('repeat', 'vertices', 'solids', STEM, WASHER, 'tip', 'partial bend', 'swap'):
            with self.subTest(case=case):
                side = deepcopy(self.new if case == 'repeat' else self.old)
                if case == 'vertices':
                    side.vertices.pop()
                elif case == 'solids':
                    side.solids.pop()
                elif case in (STEM, WASHER):
                    v, n, f, m = side.solids[case]
                    side.solids[case] = (v, n, f+1, m)
                elif case == 'partial bend':
                    side.vertices[4900] = self.new.vertices[4900]
                elif case == 'swap':
                    side.solids[RIM], side.solids[SLOT] = side.solids[SLOT], side.solids[RIM]
                elif case == 'tip':
                    for i in range(5592, 5688):
                        x, y, z = side.vertices[i]
                        side.vertices[i] = (x, y+.021, z)
                saved = deepcopy(vars(side))
                with self.assertRaisesRegex(ValueError, 'original C19 upright'):
                    port_fit.adjust(SimpleNamespace(parts={LEFT: side}))
                self.assertEqual(vars(side), saved)

    def test_key_grid_on_v91_faces_and_display_title_strip(self):
        probes = list(key_view.targets(self.old))
        titles = ('DISPLAY', 'L', 'C', 'R', 'DAY', 'DIM', 'TEST')
        self.assertEqual([label for label, _, _ in probes],
                         [(k, r, c) for k in titles for r in range(7) for c in range(15)])
        for i, title in enumerate(titles):
            group = probes[i*105:(i+1)*105]
            face = 725 + 90*i
            self.assertEqual({index for _, index, _ in group}, {face})
            # On these caps +U runs toward -Y and +V climbs along X and Z.
            corners = self.before[list(self.old.faces[face])]
            u0, u1, v0, v1 = (.30, .70, .859, .967) if i == 0 else (.06, .94, .075, .925)
            uv = np.array([(v, 1-u, v) for v in np.linspace(v0, v1, 7)
                           for u in np.linspace(u0, u1, 15)])
            expected = corners.min(0) + uv*np.ptp(corners, axis=0)
            points = np.array([p for _, _, p in group])
            np.testing.assert_allclose(points*1000., expected, rtol=0, atol=1e-8, err_msg=title)

    def test_reject_stale_key_indices_legends_and_warped_caps(self):
        for case in ('faces', 'fitting', 'legend', 'plane', 'nan', 'uv', 'blank'):
            with self.subTest(case=case):
                side = deepcopy(self.old)
                if case == 'faces':
                    side.faces.pop()
                elif case == 'fitting':
                    side.solids[STEM] = side.solids[BARREL]
                elif case == 'nan':
                    side.vertices[side.faces[815][0]] = (1., 2., float('nan'))
                elif case == 'uv':
                    side.uvs[815] = [(0., 0.)] * len(side.faces[815])
                elif case == 'blank':
                    side.patches[815] = ('cap', None)
                elif case == 'legend':
                    side.patches[815] = side.patches[905]
                else:
                    i = side.faces[815][0]
                    x, y, z = side.vertices[i]
                    side.vertices[i] = (x, y, z+.01)
                with self.assertRaises(ValueError):
                    list(key_view.targets(side))

    def test_upright_clears_recorded_key_views(self):
        cameras = json.loads(key_view.SOURCE.read_text(encoding='utf8'))['pairs']
        track = json.loads(key_view.TRACK.read_text(encoding='utf8'))['pairs']
        cameras['trackL.day'] = track['trackL.day']
        samples = list(key_view.targets(self.old))
        old, new = key_masks(self.old, self.new, self.parent.parts['PowerGrip'], samples, cameras)
        report = key_view.compare(old, new)
        # The saved scene supplies independent counts for every legend, including
        # occlusion by other objects. Only the in-memory geometry is projected here.
        path = spec.PARENT.parent / 'cockpit-29' / 'manifest.json'
        saved = json.loads(path.read_text(encoding='utf8'))
        self.assertEqual(saved['v91'], spec.V91)
        self.assertEqual(report, saved['keys'])
        views = report['views']
        self.assertEqual(len(views), 13)
        for name, mask in new.items():
            # The V86 track crop cuts through the grid. Omit off-screen samples.
            self.assertEqual(len(mask), 393 if name == 'trackL' else 735, name)
            self.assertNotIn('upright', mask.values(), name)
        for view, title in (('mouldHi', 'L'), ('mid', 'L'), ('mid', 'C'), ('trackL', 'L')):
            self.assertEqual(views[view][title]['restored'], 105)
        self.assertEqual(views['mouldHi']['DAY']['restored'], 60)
        self.assertEqual(views['trackL']['DAY']['restored'], 41)
        # At mid travel the grip still hides DAY and part of DIM. Credit only
        # samples that actually changed from an upright hit to the key face.
        self.assertEqual(views['mid']['DAY']['after'], 0)
        self.assertEqual(views['mid']['DIM']['restored'], 22)

    def test_compare_rejects_swaps_stale_masks_and_false_recovery(self):
        original = {name: {(k, 0, i): tag for k in ('L', 'C', 'DAY')
                           for i, tag in enumerate(('upright', 'face', 'grip'))}
                    for name in key_view.VIEWS}
        cleared = {name: {key: 'face' if tag == 'upright' else tag for key, tag in mask.items()}
                   for name, mask in original.items()}
        counts = key_view.compare(original, cleared)['views']['mouldHi']['L']
        self.assertEqual(counts, dict(samples=3, before=1, after=2, restored=1, obscured_by_upright=0))
        for case in ('empty', 'shifted', 'swap', 'still covered', 'other blocker', 'no baseline', 'absent'):
            with self.subTest(case=case):
                old, new = deepcopy(original), deepcopy(cleared)
                before, after = old['mouldHi'], new['mouldHi']
                if case == 'empty':
                    before.clear()
                    after.clear()
                elif case == 'absent':
                    for key in list(before):
                        if key[0] == 'DAY':
                            del before[key], after[key]
                elif case == 'shifted':
                    after['L', 1, 0] = after.pop(('L', 0, 0))
                elif case == 'swap':
                    after['L', 0, 1], after['L', 0, 2] = 'grip', 'face'
                elif case == 'still covered':
                    after['C', 0, 0] = 'upright'
                elif case == 'other blocker':
                    after['L', 0, 2] = 'face'
                else:
                    before['DAY', 0, 0] = 'face'
                with self.assertRaises(ValueError):
                    key_view.compare(old, new)


if __name__ == '__main__':
    unittest.main()
