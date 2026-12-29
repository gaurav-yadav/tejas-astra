"""V85 fixed port guide, in C08 art mm.

DDR 2019 crops this area. The folded lips, rear cover and short inboard
return are provisional shapes. The shoe and its full travel remain C08.
"""
from math import cos, pi, sin

import forms
import throttle


def _retain(bank, stock, indices):
    """Carry complete C08 shells across, including face order and swatch UVs."""
    for i in indices:
        v, nv, f, nf = stock.solids[i]
        faces = slice(f, f + nf)
        bank.shape.append(stock.vertices[v:v+nv],
                          [tuple(k-v for k in face) for face in stock.faces[faces]],
                          stock.patches[faces], stock.uvs[faces], stock.smooth[faces])


def _deck(q, stock):
    # The C08 lower frame and the deck shared two end faces at v = +/-74.
    # Draw each frame end in .45 so the overhanging deck has a clean edge.
    q.box(-3, 0, -12, 36, 147.1, 21, 'frame', r=2.9, b=.8)

    # Keep all four original perimeter loops. Turn the top into the well,
    # above both the C08 plinth and the rising ConsoleReturn_L underneath.
    start, count, _, _ = stock.solids[7]
    if count != 64:
        raise ValueError('Expected four C08 deck rings with sixteen points each')
    rim = [(245.5-y, x-3211, z-throttle.PLINTH)
           for x, y, z in stock.vertices[start:start+count]]
    rings = [rim[i:i+16] for i in range(0, count, 16)]
    for radius, height in ((1.38, 0), (1.12, -.22), (.89, -.98)):
        rings.append([(8.28*s + radius*cos(i*pi/6), 8 + 62.3*t + radius*sin(i*pi/6), height)
                      for j, (s, t) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
                      for i in range(j*3, j*3+4)])
    first = len(q.shape.faces) + 1
    q.rows(rings, 'panel')
    # Continue the original flat deck projection across the flange. A loft
    # mapping here would pull the panel grain diagonally around the corners.
    flange = first + 3*16
    offset = q.shape.solids[-1][0] + 3*16
    uv = forms.planar(rings[3] + rings[4])
    for i in range(flange, flange+16):
        q.shape.uvs[i] = [uv[k-offset] for k in q.shape.faces[i]]
    q.shape.smooth[flange:flange+16] = [False]*16
    # The two inner turns and the floor stay dark.
    q.shape.patches[flange+16:] = [('black', None)]*(2*16+1)


def _runner(q, side):
    # Section across each lip. Give each facet its own finish along the run.
    # Both caps lie in transverse planes. Taper only the last few mm of metal.
    section = q.space(lambda u, h, v: (side*u, v, h))

    def strip(profile, stations, end, rolled=()):
        first = len(q.shape.faces) + 1
        section.rows([[(u, h-drop, v) for u, h, _ in profile]
                      for v, drop in stations], end, smooth=False)
        kinds = [(kind, None) for _, _, kind in profile]
        q.shape.patches[first:-1] = kinds * (len(stations)-1)
        for k in range(len(stations)-1):
            for edge in rolled:
                q.shape.smooth[first+k*len(profile)+edge] = True

    # Paired matte folds turn into a narrow centre shadow. The shoe bottom
    # sits at +.85. These two crests retain the old floor's +.50 limit.
    strip([(1.28, -1.16, 'black'), (8.88, -1.16, 'black'),
           (8.88, -.12, 'rubber'), (8.15, .34, 'rubber'),
           (5.62, .50, 'rubber'), (3.14, .50, 'rubber'),
           (1.92, .25, 'rubber'), (1.28, -.23, 'black')],
          [(-55.6, 0), (71.24, 0)], 'black', range(2, 7))
    # A flared boot, then a narrower rolled metal edge. Keep a single
    # restrained steel highlight on the inner crown of each runner.
    strip([(9.25, -.46, 'black'), (13.03, -.46, 'black'),
           (13.03, 1.48, 'rubber'), (12.73, 2.15, 'rubber'),
           (12.18, 2.44, 'black'), (9.25, 2.44, 'black')],
          [(-56.9, .65), (-55.2, 0), (70.55, 0), (72.7, .7)], 'black')
    strip([(9.26, 1.85, 'black'), (11.84, 1.85, 'darkmetal'),
           (11.84, 3.27, 'darkmetal'), (11.42, 4.5, 'darkmetal'),
           (10.89, 4.96, 'steel'), (10.15, 5.08, 'darkmetal'),
           (9.58, 4.89, 'darkmetal'), (9.26, 4.3, 'panel')],
          [(-56.1, 1.22), (-54.55, .23), (-53.54, 0), (-52.3, 0),
           (67.8, 0), (69.05, 0), (70.25, .32), (72.04, 1.48)],
          'darkmetal', range(2, 7))


def _cover(q):
    # One clipped rear hood, returning down around the inherited IDLE tile.
    # The underside beds into the deck. The forward edge meets both boots.
    def loop(w, aft, fore, cut, h):
        return [(w, fore-cut, h), (w-cut, fore, h), (-w+cut, fore, h),
                (-w, fore-cut, h), (-w, aft+cut, h), (-w+cut, aft, h),
                (w-cut, aft, h), (w, aft+cut, h)]

    first = len(q.shape.faces) + 1
    q.rows([loop(12.5, -73.74, -54.76, 2.25, -.54),
            loop(12.5, -73.74, -54.76, 2.25, 1.08),
            loop(11.96, -73.28, -55.25, 2.04, 1.65),
            loop(11.84, -73.15, -55.41, 1.95, 3.56),
            loop(10.77, -72.45, -56.9, 1.48, 4.92),
            loop(10.28, -72.16, -57.68, 1.19, 5.14),
            loop(8.51, -71.26, -59.29, 1.16, 5.14),
            loop(8.08, -70.94, -59.69, 1.04, 4.69),
            loop(7.97, -70.83, -59.8, .96, 3.22)], 'black', smooth=False)
    q.shape.patches[first+8:first+6*8] = [('panel', None)]*(5*8)


def _inboard(q):
    # A short folded tab breaking the seat-facing edge. Stop ahead of the
    # bolster and keep the underside above the cushion, inside the side gap.
    tab = q.space(lambda u, h, v: (u, v, h))
    profile = [(12.38, -.28), (18.23, -6.22), (19.44, -5.42), (19.44, .82),
               (18.35, 2.11), (17.32, 2.58), (13.13, 2.58), (12.38, 1.63)]
    ends = [(-36.8, .865), (-36.26, 1), (-21.94, 1), (-21.4, .865)]
    tab.rows([[(16 + (u-16)*size, -1 + (h+1)*size, v) for u, h in profile]
              for v, size in ends], 'panel', smooth=False)
    q.disc(15.48, -29.1, 2.51, 1.96, .52, 'black', n=12, b=.12)
    q.disc(15.48, -29.1, 2.82, 1.46, .63, 'darkmetal', n=12, b=.18, tile='slot')


def build(kit):
    """Build AftBank_L only. Positive local u goes inboard and v forward."""
    original = forms.Kit().part('AftBank_L')
    throttle._track(original)
    stock = original.shape
    expected = {7: ('panel', None), 14: ('black', None),
                15: ('panel', 'rail'), 20: ('cap', 'text:IDLE')}
    if len(stock.solids) != 21 or any(stock.patches[f+nf-1] != expected[i]
                                     for i, (_, _, f, nf) in enumerate(stock.solids)
                                     if i in expected):
        raise ValueError('Review the C08 track shell order')
    bank = kit.part('AftBank_L')
    _retain(bank, stock, range(6))  # pitched tail and its fittings
    q = bank.space(lambda u, v, h: (3211+v, 245.5-u, throttle.PLINTH+h))
    _deck(q, stock)
    for side in (-1, 1):
        _runner(q, side)
    _cover(q)
    _retain(bank, stock, (14, 15, 20))  # forward stop, scale, IDLE
    _inboard(q)
    # Keep the four corner fixings clear of the rail artwork and castings.
    for u, v, radius in ((-17.66, -67.5, 1.28), (15.16, -67.5, 1.28),
                         (-17.66, 72.1, 1.03), (15.16, 69.25, 1.28)):
        q.disc(u, v, .09, radius*1.31, .54, 'black', n=12, b=.14)
        q.disc(u, v, .39, radius, .61, 'steel', n=12,
               b=.17, tile='fastener')
