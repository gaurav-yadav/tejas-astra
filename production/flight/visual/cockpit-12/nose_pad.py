"""Reform the front corners of the soft pan beside both fixed side boxes."""
from math import sin, pi
from forms import Shape, Part
from upholstery import _ease, _pan_height, _section, _stations

NAME = 'SM_TJ_Cushion'


def pad():
    shape = Shape(NAME)
    part = Part(shape, lambda x, y, z: (x, y, z))
    rings = []
    for x, end in _stations(2759, 3221, 24, 46):
        width = 224-38*_ease((x-3060)/94)-3*_ease((x-3150)/62)-21*end

        def crown(y):
            return 2257.5-24*end+(1-end)*(_pan_height(x, y)-2257.5)

        rings.append(_section(x, -width, width, 2136.5+20*end, crown,
                              16-9*end, 52, lambda t: sin(pi*t)))
    part.rows(rings, 'olive', side_tile='pan')
    return shape
