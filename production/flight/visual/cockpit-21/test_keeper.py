"""In-memory self-check from the project root with .venv/bin/python -B."""
import sys
import unittest

import numpy as np

import vacant
import cabin_parts as spec
import geometry, lap_bands, palette, pan_cord, test_geometry, upholstery, webbing
import keeper


def triangles(shape, solid, diagonal=0):
    """Local triangles. Skip inherited ngon caps, including concave cloth ends."""
    _, _, start, count = shape.solids[solid]
    faces = [f for f in shape.faces[start:start+count] if len(f) == 4]
    quads = np.roll(np.asarray(faces), -diagonal, axis=1)
    indices = quads[:, (0, 1, 2, 0, 2, 3)].reshape(-1, 3)
    points = np.asarray(shape.vertices)[indices] - (3088, 33, 2263.5)
    return points @ np.array([[.8, .6, 0], [.6, -.8, 0], [0, 0, 1]])


def heights(tris, samples):
    """Bottom and top at each point, by vertical ray. A miss gives +inf, -inf."""
    xy = np.asarray(samples)
    uv = tris[:, :, :2]
    keep = ((uv.min(1) <= xy.max(0)) & (uv.max(1) >= xy.min(0))).all(1)
    a, b, c = tris[keep].transpose(1, 0, 2)
    b, c = b-a, c-a
    det = b[:, 0]*c[:, 1] - c[:, 0]*b[:, 1]
    a, b, c, det = (v[abs(det) > 1e-9] for v in (a, b, c, det))
    dx, dy = (xy[:, None, :] - a[:, :2]).transpose(2, 0, 1)
    u = (dx*c[:, 1] - dy*c[:, 0])/det
    v = (dy*b[:, 0] - dx*b[:, 1])/det
    hit = (u >= -1e-8) & (v >= -1e-8) & (u+v <= 1+1e-8)
    z = a[:, 2] + u*b[:, 2] + v*c[:, 2]
    return (np.where(hit, z, np.inf).min(1, initial=np.inf),
            np.where(hit, z, -np.inf).max(1, initial=-np.inf))


def crosses(left, right):
    """Triangle overlap by separating axes. Exclude shared vertices on one shell."""
    low, high = right.min(1), right.max(1)
    for start in range(0, len(left), 64):
        tri = left[start:start+64]
        i, j = np.nonzero(((tri.min(1)[:, None] <= high) &
                           (tri.max(1)[:, None] >= low)).all(2))
        p, q = tri[i], right[j]
        if left is right:
            shared = (p[:, :, None] == q[:, None]).all(3).any((1, 2))
            keep = (start+i < j) & ~shared
            p, q = p[keep], q[keep]
        if not len(p):
            continue
        ep, eq = (np.roll(x, 1, axis=1)-x for x in (p, q))
        a, b = (np.cross(e[:, 0], e[:, 1])[:, None] for e in (ep, eq))
        axes = np.concatenate((a, b, np.cross(ep[:, :, None], eq[:, None]).reshape(-1, 9, 3),
                               np.cross(ep, a), np.cross(eq, b)), axis=1)
        d = np.einsum('ijk,ilk->ijl', axes, p)
        h = np.einsum('ijk,ilk->ijl', axes, q)
        separated = (d.max(2) < h.min(2)-1e-9) | (h.max(2) < d.min(2)-1e-9)
        if (~separated.any(1)).any():
            return True
    return False


class KeeperTests(test_geometry.GeometryTests):
    # Inherit C09 directed edge, volume, finite face and UV area checks.
    @classmethod
    def setUpClass(cls):
        cls.original = spec.upper.lap()
        cls.kit = spec.upper.lap()
        keeper.apply(cls.kit)
        cls.left, cls.right = spec.upper.LAP
        cls.shape = cls.kit.parts[cls.left]
        # C09 surrogate upper seeds. The last lap runs follow fixed drape controls.
        nearby = geometry.Kit(test_geometry.shoulder_seeds())
        for module in (webbing, lap_bands, upholstery, pan_cord):
            module.build(nearby)
        cls.near = nearby.parts

    def test_kit(self):
        self.assertEqual(self.original.parts.keys(), self.kit.parts.keys())
        self.assertEqual(vars(self.original.parts[self.right]), vars(self.kit.parts[self.right]))
        old = self.original.parts[self.left]
        for field in ('vertices', 'faces', 'patches', 'uvs', 'smooth', 'solids'):
            before = getattr(old, field)
            self.assertEqual(getattr(self.shape, field)[:len(before)], before)
        self.assertEqual(len(self.shape.solids), len(old.solids)+2)
        self.assertEqual(len(self.shape.faces), len(self.shape.smooth))
        self.assertLessEqual(self.shape.triangles()-old.triangles(), 1700)
        new = np.asarray(self.shape.vertices[len(old.vertices):])
        loop = np.asarray(self.near['SM_TJ_In_PanLoop'].vertices)
        self.assertGreater(loop[:, 0].min()-new[:, 0].max(), 4.9)
        for name in ('SM_TJ_Bolster_L', 'SM_TJ_In_LapEdge_R', self.right):
            other = np.asarray((self.near | self.kit.parts)[name].vertices)
            self.assertTrue(((new.max(0) < other.min(0)) | (new.min(0) > other.max(0))).any())

    def test_palette(self):
        self.assertEqual(self.kit.tiles(), self.original.tiles())
        sizes = palette.rectangles()
        first = len(self.original.parts[self.left].faces)
        for patch, uv, face in zip(self.shape.patches[first:], self.shape.uvs[first:],
                                   self.shape.faces[first:], strict=True):
            self.assertEqual(len(face), 4)
            margin = np.minimum(uv, 1-np.asarray(uv)) * (np.array(sizes[patch])-1)
            self.assertGreater(margin.min(), 3)

    def test_contact(self):
        for diagonal in (0, 1):
            bar, neck, disk, curl, grey, fold, base = (
                triangles(self.shape, i, diagonal) for i in range(7))
            olive, web, seat = (triangles(self.near[name], 0, diagonal) for name in
                                ('SM_TJ_In_LapEdge_L', 'SM_TJ_In_ShoulderWeb_L', 'SM_TJ_Cushion'))
            for shell in (fold, base):
                self.assertFalse(crosses(shell, shell))
            for shell in (bar, curl, olive):
                self.assertTrue(crosses(fold, shell))
            for shell in (bar, disk, web, seat):
                self.assertTrue(crosses(base, shell))
            for shell in (disk, web, seat, base):
                self.assertFalse(crosses(fold, shell))
            # All new backing vertices remain below the printed face. The fold
            # stays entirely behind the disc, including its rolled outer edge.
            self.assertLess(base[:, :, 2].max(), disk[:, :, 2].max()-2)
            self.assertLess(fold[:, :, 1].max(), disk[:, :, 1].min())
            for top, bottom, points, limit in (
                (fold, olive, [(9, t) for t in np.linspace(-49, -6, 173)], .8),
                (fold, bar, [(u, -4) for u in np.linspace(-5, 20, 51)], 1.1),
                (base, seat, [(u, t) for u in (-14, 0, 14) for t in range(1, 39)], .5),
            ):
                gap = heights(top, points)[0]-heights(bottom, points)[1]
                self.assertTrue(((gap < 0) & (gap > -limit)).all(), (gap.min(), gap.max()))
            # The free edge lifts, then closes back on the underlying ply.
            side = [(-3, t) for t in (-47, -21, -6)]
            gap = heights(fold, side)[0]-heights(olive, side)[1]
            self.assertTrue(gap[0] < 0 and 1 < gap[1] < 2.5 and gap[2] < 0)


if __name__ == '__main__':
    unittest.main()
