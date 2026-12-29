"""C08 smooth option A. All dimensions are in cockpit root millimetres."""

from math import cos, radians, sin


def _toe_plane(offset):
    # Same origin, image-right axis and 19 degree lean as cockpit/refine.py.
    s, c = sin(radians(19)), cos(radians(19))

    def project(u, v, depth):
        return (3444 + v * s - depth * c, offset - u, 2186 + v * c + depth * s)

    return project


def _outline(depth, inset):
    # Concentric offsets keep the rolled edge even around the larger lower corners.
    ring = []
    for x, y, radius, start in (
        (16, -18, 22, 270),
        (27, 33, 11, 0),
        (-27, 33, 11, 90),
        (-16, -18, 22, 180),
    ):
        for step in range(8):
            angle = radians(start + 90 * step / 7)
            r = radius - inset
            ring.append((x + r * cos(angle), y + r * sin(angle), depth))
    return ring


def _toe(pad, side):
    # The last turn back into the lip puts the seam in physical shadow.
    shell = [
        (-10, 3), (-9.3, 1.3), (-8, 0.3), (-6.5, 0),
        (5.6, 0), (7, 0.4), (8, 1.5), (8.4, 2.8),
        (8.4, 3.7), (7.8, 4.5), (7, 4.5),
    ]
    pad.rows([_outline(d, i) for d, i in shell], 'darkmetal')
    pad.rows([_outline(6, 4.6), _outline(8, 4.6)], 'black', smooth=False)
    face = [(7.6, 5.0), (9., 5.), (10., 5.3), (10.6, 5.9), (10.8, 6.6)]
    pad.rows([_outline(d, i) for d, i in face], 'rubber', tile='toe:' + side)


def _returns(well, slope):
    # The raked back beds into the tray and stops below the carrier.
    slope.box(0, 3, -31.5, 112, 80, 7, 'black', r=3, b=0.7)
    for sign in (-1, 1):
        slope.box(sign * 50, 14, -16, 9, 35, 25, 'frame', r=3, b=1)
        # Short transverse glints visible either side of the smooth face.
        end = slope.space(lambda x, y, z: (sign * z, 6 + x, y - 3))
        end.turn(0, 0, [(36.8, 5), (39.8, 5), (39.8, 6.4), (41, 6.4),
                        (41.6, 5.8), (41.6, 3.2), (46.6, 3.2)], 'darkmetal')
        end.disc(0, 0, 43.7, 4.2, 5, 'steel', n=16, b=0.35)
        end.disc(0, 0, 42.4, 4.45, .85, 'panel', n=16, b=.18)
        slope.disc(sign * 50, 22, -3.09, 2.25, 1.5, 'darkmetal', n=12, b=.32, tile='slot')

    # Shallow folded sides rise towards the dark back. Step the outer side
    # beyond the end of the sidebox (X 3426) before widening the recess.
    for lateral, start in ((72, 3350), (179, 3300)):
        def section(y):
            return [(start, y, 2142), (3432, y, 2142), (3432, y, 2169),
                    (start, y, 2151)]

        well.rows([section(lateral - 1.6), section(lateral + 1.6)], 'frame', smooth=False)
    well.box(3458, 78, 2180, 60, 16, 73, 'panel', r=4, b=1)
    well.box(3458, 187, 2155.5, 60, 19, 27, 'panel', r=3, b=1)
    well.box(3459, 193, 2191, 58, 8, 51, 'frame', r=2, b=0.7)


def _floor(well, side):
    # Tray rests on the tub at 1871.5 world + 266 root offset. Keep its
    # edges between the 56.5 mm plinth and 183 mm sidebox boundaries.
    well.box(3342, 119.75, 2140.25, 304, 124.5, 5.5, 'panel', r=6, b=0.8)
    heel = well.space(lambda u, v, d: (3340 + v, 130 - u, 2143 + d))
    heel.box(0, 0, 0.35, 81, 133, 1.5, 'black', r=4, b=0.35)
    heel.box(0, 0, 1.6, 77, 129, 1.8, 'darkmetal', r=3, b=0.6, tile='heel:' + side)
    # Folded shoulders make a rim at the edges of the worn heel surface.
    for u in (-34.7, 34.7):
        heel.box(u, 0, 2.48, 1.15, 108, .48, 'panel', r=.5, b=.15, n=2)
        heel.box(u + (.86 if u > 0 else -.86), 0, 2.62, 1.07, 108, .7,
                 'darkmetal', r=.43, b=.24, n=2)
    for u in (-44, 44):
        for v in (-51, 51):
            heel.disc(u, v, 0.1, 3.2, 0.8, 'black', n=10)
            heel.disc(u, v, 0.65, 2.5, 1.1, 'darkmetal', n=10, b=0.3, tile='fastener')


def build(kit):
    for side, sign in (('L', 1), ('R', -1)):
        plane = _toe_plane(sign * 138)
        pad = kit.part('ToePad_' + side, plane)
        well = kit.part('Footwell_' + side)
        _toe(pad, side)
        tray = well.space(lambda x, y, z: (x, sign * y, z))
        _floor(tray, side)
        _returns(tray, well.space(plane))
