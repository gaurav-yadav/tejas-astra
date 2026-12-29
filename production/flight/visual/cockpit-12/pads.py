"""V84 C12 footwell shape trial. All dimensions are provisional artwork in mm."""

from math import isfinite

from footwells import _floor, _returns, _toe, _toe_plane


class _TallerToe:
    """Extend the straight sides before C08 computes the cap and edge UVs."""

    def __init__(self, pad, rise):
        self.pad = pad
        self.rise = rise

    def rows(self, rings, material, **options):
        # C08 samples only the four corner arcs. Translate the two upper
        # arcs together so both the broad lower roll and rim width survive.
        raised = [[(u, v + self.rise if v > 0 else v, d) for u, v, d in ring]
                  for ring in rings]
        self.pad.rows(raised, material, **options)


def _lower_heel(x, y, z):
    # Leave the tray, backing and fastener heads intact. Above their high
    # point, ease the insert lip and both narrow shoulders down by a quarter.
    return x, y, z - .25 * max(0., z - 2144.2)


def build(kit, rise=11.0):
    """Add the four fixed C08 parts. Rise is along the toe face towards the panel."""
    if not isfinite(rise) or rise < 0:
        raise ValueError("Expected a finite, nonnegative toe rise in mm")
    for side, sign in (('L', 1), ('R', -1)):
        plane = _toe_plane(sign * 138)
        pad = kit.part('ToePad_' + side, plane)
        well = kit.part('Footwell_' + side)
        _toe(_TallerToe(pad, rise), side)
        tray = well.space(lambda x, y, z: (x, sign * y, z))
        _floor(tray.space(_lower_heel), side)
        _returns(tray, well.space(plane))
