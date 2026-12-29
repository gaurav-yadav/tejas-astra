"""Coplanar face regression for C08 lofts. NumPy only, no scene access.

Import overlaps and pass one or more forms.Shape instances in model mm::

    kit, _ = station.build()
    hits = overlaps(*kit.parts.values(), min_mm2=1.0)
    exposed_candidates = [h for h in hits if h.same_facing]

Hit.a and Hit.b are (shape.name, solid, face), both indices zero-based
and local to the shape. same_facing compares the supplied windings. Opposed
normals often indicate a buried joint. Neither orientation proves visibility.
The query covers authored planar polygons and skips warped faces.
"""
from math import fsum
from typing import NamedTuple

import numpy as np


class Hit(NamedTuple):
    a: tuple[str, int, int]
    b: tuple[str, int, int]
    area_mm2: float
    same_facing: bool


def _clip(poly, a, b):
    """Keep the left half-plane of the directed edge a -> b."""
    out = []
    dx, dy = b - a
    for i, p in enumerate(poly):
        prev = poly[i-1]
        last, d = (dx*(v[1]-a[1]) - dy*(v[0]-a[0]) for v in (prev, p))
        if (d < 0) != (last < 0):
            out.append(prev + (p-prev)*(last/(last-d)))
        if d >= 0:
            out.append(p)
    return out


def _area(p, q, normal):
    # Project along the dominant axis. A signed fan handles concave clips,
    # and the signed boundary integral cancels retraced edges of split pieces.
    axis = np.abs(normal).argmax()
    origin = q[0]
    p, q = (np.delete(loop-origin, axis, axis=1) for loop in (p, q))
    terms = []
    for a, b in zip(q[1:], q[2:]):
        turn = a[0]*b[1] - a[1]*b[0]
        if turn == 0:
            continue
        if turn < 0:
            a, b = b, a
        cut = p
        for start, end in ((q[0], a), (a, b), (b, q[0])):
            cut = _clip(cut, start, end)
        area2 = fsum(cut[i-1][0]*v[1] - cut[i-1][1]*v[0] for i, v in enumerate(cut))
        terms.append(area2 if turn > 0 else -area2)
    return abs(fsum(terms)) / (2*abs(normal[axis]))


def overlaps(*shapes, min_mm2=1., tol_mm=1e-5) -> list[Hit]:
    """Return Hits by decreasing area, within and across the supplied shapes.

    Test distinct solids once. Require both loops within tol_mm of both
    planes and near-parallel normals of either sign. Apply min_mm2 per face
    pair after clipping in model mm². Ignore numerical dust up to 1e-10 mm²,
    including edge and point contacts. Pass min_mm2=0 for the full scan.
    """
    if not np.isfinite([min_mm2, tol_mm]).all() or min_mm2 < 0 or tol_mm < 0:
        raise ValueError("Expected finite, nonnegative area and distance")
    refs, loops, starts = [], [], []
    for shape in shapes:
        xyz = np.asarray(shape.vertices, dtype=float)
        for solid, (_, _, first, count) in enumerate(shape.solids):
            starts.append(len(loops))
            for face in range(first, first+count):
                refs.append((shape.name, solid, face))
                loops.append(xyz[list(shape.faces[face])])
    if len(starts) < 2:
        return []

    # Shift each loop to its first vertex for a stable area vector. The
    # closing cross product vanishes, including across loop boundaries.
    sizes = np.array(list(map(len, loops)))
    idx = sizes.cumsum() - sizes
    points = np.concatenate(loops)
    rel = points - np.repeat(points[idx], sizes, axis=0)
    n = np.add.reduceat(np.cross(rel, np.roll(rel, -1, axis=0)), idx, axis=0)
    length = np.linalg.norm(n, axis=1, keepdims=True)
    n /= np.where(length > 0, length, 1.)
    lo, hi = (op.reduceat(points, idx, axis=0) for op in (np.minimum, np.maximum))
    low, high = np.minimum.reduceat(lo, starts), np.maximum.reduceat(hi, starts)
    near = (low[:, None] <= high + tol_mm).all(axis=2)
    spans = [slice(i, j) for i, j in zip(starts, starts[1:]+[len(loops)])]
    hits = []
    for i, j in zip(*np.nonzero(np.triu(near & near.T, 1))):
        a, b = spans[i], spans[j]
        x, y = np.nonzero(abs(n[a] @ n[b].T) >= 1 - 1e-12)
        x, y = x+a.start, y+b.start
        keep = ((lo[x] <= hi[y]+tol_mm) & (lo[y] <= hi[x]+tol_mm)).all(axis=1)
        for u, v in zip(x[keep], y[keep]):
            pair = np.vstack((loops[u], loops[v]))
            if any(abs((pair-loops[k][0]) @ n[k]).max() > tol_mm for k in (u, v)):
                continue
            area = _area(loops[u], loops[v], n[u])
            if area > 1e-10 and area >= min_mm2:
                hits.append(Hit(refs[u], refs[v], float(area), bool(n[u] @ n[v] > 0)))
    return sorted(hits, key=lambda h: -h.area_mm2)
