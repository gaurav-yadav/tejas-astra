"""Narrow continuous inner return visible below the two upper fields in LIMA."""
from upper_channel import _loft


def apply(part):
    # Smooth fall at the ends, with the cross rib standing on the inner lip.
    def section(x,drop):
        return [(x,y,z) for y,z in (
            (-10.88,-2.58),(-8.59,-2.58),(-8.59,2.30-drop),
            (-9.24,3.01-drop),(-10.07,3.01-drop),(-10.88,2.11-drop))]
    xs=(1.45,5.02,16.12,27.88,44.88,61.88,79.11,85.21,
        95.88,112.88,129.88,144.6,150.7,154.9)
    _loft(part,[section(x,1.36 if x in (xs[0],xs[-1]) else 0.) for x in xs],
          (1,'ash'),(2,'metal'),(3,'metal'),(4,'ash'))
