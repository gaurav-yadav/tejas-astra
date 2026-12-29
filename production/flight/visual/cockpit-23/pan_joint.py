"""V89 floor trial in C08 model mm. DDR 2019 suggests a faint join and
scattered dark points. Glare and the different Udayblr 2016 view leave
their positions, depth and head treatment provisional.
"""
from math import cos, sin


def _joint(tray):
    # In section the panel-coloured lips turn down to a narrow dark valley.
    # Keep the valley above the uncut pan and bury the entire underside.
    # Both windings start on a buried corner for clean end-cap triangle fans.
    section = ((.78, -.23), (.39, .15), (0., .07), (-.39, .15), (-.78, -.23))
    joint = tray.space(lambda dx, h, y: (3360.25 + dx, y, h))
    first = len(tray.shape.faces)
    joint.rows([[(dx, h, y) for dx, h in section] for y in (72.6, 173.4)],
               'panel', smooth=False)
    tray.shape.patches[first+2:first+4] = [('black', None)] * 2


def _head(tray, x, y, angle):
    # One continuous dark rim and sunken centre. Turn the existing slot
    # swatch with the head so only a small part can catch the light.
    c, s = cos(angle), sin(angle)
    head = tray.space(lambda u, v, h: (x + c*u - s*v, y + s*u + c*v, h))
    head.turn(0, 0, [(-.24, 2.26), (.28, 1.86), (.08, .98)],
              'black', n=10, smooth=False)
    head.shape.patches[-1] = ('darkmetal', 'slot')


def apply(kit):
    """Append three closed solids per well to the unaltered V87/V88 pans."""
    from forms import Part

    wells = []
    for side, sign in (('L', 1), ('R', -1)):
        name = 'Footwell_' + side
        shape = kit.parts.get(name)
        if (shape is None or shape.name != name or len(shape.solids) != 28
                or shape.solids[0] != (0, 64, 0, 50)
                or shape.vertices[48] != (3493.2, sign*176., 2143.)):
            raise ValueError('Expected the original V87/V88 pan in ' + name)
        wells.append(Part(shape, lambda x, y, h, k=sign: (x, k*y, 2143. + h)))

    for tray in wells:
        _joint(tray)
        _head(tray, 3367.9, 90.5, -.34)
        _head(tray, 3365.6, 154.5, .72)
