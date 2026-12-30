"""V91 optional soft shoulder trial in C08 model mm.

Udayblr 2016 shows broad shoulders above the two short lateral highlights.
Keep the darker value seen under the displays in DDR 2019. The upper cuts,
depth of the folds and left/right symmetry are provisional.
"""
from math import dist


def _section(height, inner, outer, face, back):
    # Across the face, then around the longer outboard fold. Keep the
    # bevel directions constant so even the taper gives planar quads.
    return [(u, depth, height) for u, depth in (
        (inner + .75, back), (inner, back + .75),
        (inner, face - .82), (inner + .82, face),
        (outer - 2.1, face), (outer - .74, face - .42),
        (outer, face - 1.3), (outer, back + .82), (outer - .82, back))]


def _shoulder(part):
    # The low end turns away above the glint and enters the old side tab.
    # Bring the face forward at 25.9 so its slope eases steadily from the
    # buried end into the upper rake. Keep the tip and outer widths fixed.
    rings = [_section(*row) for row in (
        # rise, inner, outer, face, back
        (13.2, 42.30, 54.80, -4.3, -8.8),
        (14.0, 40.85, 55.25, -2.4, -9.6),
        (16.6, 39.55, 55.80, -1.4, -10.2),
        (25.9, 39.35, 57.70, .40, -10.8),
        (30.0, 39.30, 58.00, .96, -11.1),
        (33.2, 39.30, 58.00, 1.21, -11.3),
        (60.8, 39.65, 57.45, -.50, -13.0),
        (64.1, 39.85, 56.30, -1.1, -13.2),
        (67.2, 40.90, 52.50, -2.9, -12.8),
        (68.0, 41.70, 51.70, -4.1, -12.0),
    )]
    part.rows(rings, 'black', smooth=False)
    # A narrow catch on the turned edge. Keep both ends and the deep
    # returns in shadow, using only unmarked swatches from the well.
    first = part.shape.solids[-1][2] + 1
    for band in range(len(rings) - 1):
        start = first + band * len(rings[0]) + 2
        part.shape.patches[start:start+4] = [
            ('panel', None), ('panel', None), ('frame', None), ('panel', None)]
        # Blend the broad face and both outboard bevels down the full run.
        # Leave the inboard crease, deep returns and two caps flat.
        part.shape.smooth[start+1:start+4] = [True] * 3


def apply(controls):
    """Append one closed profile per V89/V90 Footwell. Check both before editing."""
    from footwells import _toe_plane
    from forms import Part

    plane = _toe_plane(123.)
    wells = []
    for side, sign in (('L', 1), ('R', -1)):
        name = 'Footwell_' + side
        shape = controls.parts.get(name)

        def local(u, v, d, k=sign):
            x, y, z = plane(-u, v, d)
            return x - 58., k*y, z

        if (shape is None or shape.name != name or len(shape.solids) != 31
                or len(shape.vertices) != 1406 or len(shape.faces) != 1107
                or shape.solids[14] != (536, 48, 400, 38)
                or shape.solids[28] != (1336, 10, 1056, 7)
                or dist(shape.vertices[536], local(48.74, 22.7, -30.65)) > 1e-6
                or shape.vertices[1336] != (3361.03, sign*72.6, 2142.77)):
            raise ValueError('Expected the V89/V90 outer tab and pan joint in ' + name)
        # Positive u runs outboard on either well. Slope the ends slightly
        # and turn the broad face towards the seat.
        wells.append(Part(shape, local).space(
            lambda u, d, h: (u, h - .115*(u - 40.), d + .08*(u - 52.5))))

    for part in wells:
        _shoulder(part)
