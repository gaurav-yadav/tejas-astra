"""C13 right shoulder study. Static dressing in C08 millimetres."""

from consoles import _dial, _key, _label, _plate, _toggle


def _post(face, u, v, height, lean, finish):
    face.disc(u, v, .39, 5.6, 1.12, 'darkmetal', 16, .19)
    face.turn(u, v, [(.84, 4.17), (1.1, 4.63), (2.5, 4.63), (2.97, 4.08)],
              'steel', 6, smooth=False, phase=.29+lean)
    face.turn(u, v, [(2.74, 3.38), (3.35, 3.38), (4.38, 2.6), (4.7, 1.84)], 'black', 14)
    stem = face.space(lambda a, b, d: (u+a, v+b+lean*(d-4), d))
    taper = height-5.61
    stem.turn(0, 0, [(4.15, 1.74), (4.79, 1.5), (taper, 1.16), (taper+.65, 1.55)], 'steel', 12)
    stem.turn(0, 0, [(taper-.68, 1.1), (taper-.50, 1.52), (taper-.22, 1.52), (taper+.26, 1.31)],
              'darkmetal', 10)
    stem.turn(0, 0, [(taper+.26, 1.47), (taper+.8, 1.98), (height-1.25, 2.25),
                     (height-.52, 2.08), (height, 1.54)], finish, 12)


def build(kit):
    bank = kit.part('AftBank_R')
    deck = bank.space(lambda u, x, d: (x, -254-u, 2243 + (x-2955)*12/199 + d))
    deck.box(0, 3072.4, -5.9, 31, 162.8, 5, 'frame', 1.8, .5, 2)
    rear = _plate(deck, 0, 3036, 29, 84, narrow=True)
    _dial(rear, 0, -22, 30, 9.5)
    _label(rear, 0, -9, 'DIM')
    _dial(rear, 0, 6, -17, 9.5)
    _key(rear, 0, 25, 'TEST', width=15)
    mid = _plate(deck, 0, 3117, 29, 72, narrow=True)
    for v, lean, tip in ((-20, -.29, 'cap'), (0, .24, 'ivory'), (20, -.22, 'cap')):
        _toggle(mid, 0, v, lean, tip)

    # Give the tray a full base and a rolled lip parallel to the fixed return.
    tray = bank.space(lambda u, v, d: (3196+v, -235-u, 2261.8 + v*.065 + d))
    # Extend the narrow inner side of the box to the floor. Fold it back
    # into the full-width portion of the stock box below the forward lip.
    bank.box(3199, -224.7, 2196, 86, 48, 118, 'panel', 4.9, 1.52, 3)
    tray.box(0, 0, -10.37, 66.4, 81.6, 14.7, 'frame', 3.7, .69, 2)
    tray.box(0, 0, -1.99, 68, 82, 4.28, 'frame', 3, .73, 2)
    tray.box(0, 0, 1.61, 64.6, 79, 3.78, 'panel', 2, .56, 2)
    face = tray.space(lambda a, v, d: (a, v, d+3.5))
    for u in (-29, 29):
        for v in (-36, 36):
            face.disc(u, v, .14, 1.65, .64, 'darkmetal', 10, tile='slot')
    face.box(0, 16, .92, 53, 32, 2.2, 'panel', 2.5, .47, 2, tile='posts')
    step = face.space(lambda a, v, d: (a, v, d+2.02))
    _post(step, -17, 16, 14.4, -.18, 'red')
    _post(step, 0, 16, 17.5, .26, 'cap')
    _post(step, 17, 16, 21.2, -.18, 'steel')
    _dial(face, 16, -18, 18, 11)
    face.box(-11, -18, .38, 32, 20, 1.09, 'black', 2, .3, 1)
    keys = face.space(lambda a, v, d: (a, v, d+.925))
    for u, name in ((-18, 'B'), (-4, 'C')):
        _key(keys, u, -18, name, width=10.4, height=12)
