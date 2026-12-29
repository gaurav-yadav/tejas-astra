"""C08 static console dressing. Dimensions in mm, independent of the grip parent."""

from math import cos, radians, sin, tau


def _plate(deck, u, x, width, length, *, narrow=False):
    """Seat a removable graphite face in the deck and return its top frame."""
    face = deck.space(lambda a, v, d: (u + a, x + v, d))
    face.box(0, 0, -2, width, length, 4, 'panel', 2, .55, 2)
    dx = width / 2 - 3.3
    dy = length / 2 - 3.3
    for a in (-dx, dx):
        for v in (-dy, dy):
            face.disc(a, v, .19, 1.65, .64, 'darkmetal' if narrow else 'steel',
                      12, .14, tile='slot' if (a * v) > 0 else 'fastener')
    if narrow:
        # The long rail insets only have one row of controls.
        face.box(0, 0, .22, width - 6, length - 13, .8, 'black', 1.5, .2, 2)
        return face.space(lambda a, v, d: (a, v, d + .62))
    return face


def _group(p, u, x, w, h, legend):
    p.box(u, x, .23, w, h, .86, 'black', 1.4, .2, 2, tile='group:' + legend)
    return p.space(lambda a, v, d: (a + u, v + x, d + .66))


def _label(p, u, x, name, width=11):
    p.box(u, x, .075, width, 4.2, .26, 'panel', .4, .09, 1, tile='text:' + name)


def _key(p, u, x, name, active=False, width=13, height=11):
    # Fold the lip back down into the well. Only the crown clears the rim.
    rings = []
    for z, margin, cut in ((-.2, 1.3, 1.55), (3.3, 1.3, 1.55), (3.8, .8, 1.25),
                           (3.8, .45, 1), (3.45, .1, .8), (1.8, .1, .8)):
        a, v = width/2 + margin, height/2 + margin
        corners = [(-a+cut, -v), (a-cut, -v), (a, -v+cut), (a, v-cut),
                   (a-cut, v), (-a+cut, v), (-a, v-cut), (-a, -v+cut)]
        rings.append([(u + du, x + dx, z) for du, dx in corners])
    p.rows(rings, 'darkmetal', smooth=False)
    p.box(u, x, 1.93, width, height, .46, 'black', .85, 0, 1)
    mark = ('lit:' if active else 'key:') + name
    p.box(u, x, 3.1, width - 1.1, height - 1.1, 2.35, 'cap', 1.25, .72, 2, tile=mark)


def _test(p, u, x):
    p.box(u, x, 1.1, 12, 11, 2.55, 'frame', 1.8, .42, 2)
    p.turn(u, x, [(2.12, 4.66), (2.79, 4.76), (3.54, 4.44),
                  (3.74, 4.04), (3.74, 3.80), (3.42, 3.54)], 'darkmetal', 20)
    p.disc(u, x, 3.34, 3.68, .8, 'black', 18, .18)
    p.turn(u, x, [(3.49, 3.08), (4.97, 3.08), (5.49, 2.74), (5.56, 2.16)], 'red', 20)


def _toggle(p, u, x, lean, tip='cap'):
    # Separate washer, hex nut, ball socket and canted two-tone shaft.
    p.disc(u, x, .47, 5.2, 1.2, 'darkmetal', 14, .25)
    p.turn(u, x, [(.96, 3.7), (1.3, 4.2), (2.7, 4.2), (3.1, 3.6)],
           'steel', 6, smooth=False, phase=.35 * lean)
    p.turn(u, x, [(2.9, 2.95), (3.55, 2.95), (4.4, 2.1)], 'black', 12)
    stem = p.space(lambda a, v, d: (u + a, x + v + lean * (d - 4), d))
    stem.turn(0, 0, [(3.9, 1.6), (5.5, 1.25), (11.8, 1.05), (12.4, 1.4)], 'steel', 10)
    stem.turn(0, 0, [(10.93, 1.2), (11.32, 1.36), (11.87, 1.36), (12, 1.15)],
              'darkmetal', 12)
    if tip=='steel':
        stem.turn(0, 0, [(11.88, 1.32), (13.2, 1.61), (16.9, 1.84),
                         (17.57, 1.58), (17.80, 1.04)], tip, 12)
    else:
        stem.turn(0, 0, [(11.89, 1.58), (12.36, 1.93), (16.6, 1.99),
                         (17.36, 1.74), (17.65, 1.36)], tip, 12)


def _dial(p, u, x, angle, radius=10):
    """Tick print stays on the fixed base. The cap and its index turn together."""
    k = radius / 10
    p.disc(u, x, .4, radius, 1.1, 'panel', 24, .18, tile='scale')
    p.turn(u, x, [(.8, 7.1*k), (1.6, 7.1*k), (2, 6.6*k)], 'steel', 20)
    p.turn(u, x, [(1.8, 6.25*k), (3.2, 6.25*k), (3.6, 5.7*k)], 'black', 20)
    turn = radians(angle)
    c, s = cos(turn), sin(turn)
    crown = p.space(lambda a, v, d: (u + k*(a*c - v*s), x + k*(a*s + v*c), 3 + d*k))
    # A scalloped belt breaks the silhouette at a lean. End rings stay circular.
    rings = []
    for z, outer, inner in ((0, 5.3, 5.3), (1, 6.65, 5.55), (6.35, 6.5, 5.34), (7, 5.3, 5.3)):
        ring = []
        for i in range(36):
            a = tau * i / 36
            r = inner if i % 3 == 0 else outer
            ring.append((r*cos(a), r*sin(a), z))
        rings.append(ring)
    crown.rows(rings, 'rubber', smooth=False)
    crown.turn(0, 0, [(6.8, 5.25), (7.46, 5.25), (7.96, 4.72)], 'cap', 20, tile='index')


def _side(kit, tag, sign):
    # Same rake as the fixed ConsoleReturn. Its crosspiece spans 3302.5..3307.5.
    def ledge(u, x, d):
        return x, sign*227 - u, 2264 + (x - 3290)*.065 + 8 + d

    deck = kit.part('SidePanel_' + tag, ledge)
    left = tag == 'L'
    start = 3287 if left else 3250
    # Bury the light tray in Sidebox and let the existing trim stand proud.
    deck.box(0, (start + 3377)/2, -6.1, 73.6, 3377 - start, 5.4, 'paint', 1.6, .6, 2)
    front = _plate(deck, 0, 3342.5, 72, 68)
    if left:
        # Flush, fastened blank between the existing trim and the sliding guide.
        deck.box(18.5, 3267, -6, 35, 37, 5.75, 'paint', 2, .46, 2)
        blank = _plate(deck, 18.5, 3267, 33, 35)
        blank.box(0, 0, .14, 21, 21, .58, 'panel', 1.8, .23, 2)
        # Leave the aft end flush beside the grip. Only the keys approach it.
        cover = _plate(deck, 0, 3295, 72, 14)
        cover.box(0, 0, .22, 48, 8, .8, 'black', 1, .18, 1, tile='groove')
        display = _group(front, 0, 11.5, 55, 39, 'DISPLAY')
        for v, names in ((3.8, ('L', 'C', 'R')), (-10.5, ('DAY', 'DIM', 'TEST'))):
            for a, name in zip((-17, 0, 17), names):
                _key(display, a, v, name, name == 'C', 14, 10.2)
        light = _group(front, 0, -20, 55, 22, 'LIGHT')
        for a, name, angle in ((-14, 'PANEL', 14), (14, 'MAP', -31)):
            _dial(light, a, -.3, angle, 7)
            _label(light, a, -8.8, name, 13)
        return

    # A narrow edge of exposed paint separates the two lower panels.
    deck.box(0, 3276, -1.97, 1.72, 49, 4.12, 'paint', .66, .23, 2)
    integral = _plate(deck, -18.5, 3276, 35.2, 52)
    bank = _group(integral, 0, 0, 30, 39, 'INTEGRAL')
    for a, name, angle in ((-7.4, 'DIM', 36), (7.4, 'BRT', -24)):
        _dial(bank, a, 0, angle, 6.85)
        _label(bank, a, -11, name)
    local = _plate(deck, 18.5, 3276, 35.2, 52)
    keys = _group(local, 0, 7, 31, 18, 'LOCAL')
    for a, name in zip((-10, 0, 10), 'ABC'):
        _key(keys, a, -2, name, name == 'B', 7.2, 8)
    _test(local, -8, -10)
    _label(local, -8, -19, 'TEST')
    _dial(local, 7, -10, 18, 6.5)
    _label(local, 7, -19, 'DIM')

    lamps = _group(front, -12, 10, 44, 34, 'LIGHTS')
    for a, name, lean, tip in ((-14, 'PANEL', .23, 'cap'), (0, 'FLOOD', -.32, 'cap'),
                               (14, 'MAP', .12, 'steel')):
        _toggle(lamps, a, 0, lean, tip)
        _label(lamps, a, -10, name, 12)
    pair = _group(front, 22, 10, 21, 34, 'MODE')
    _key(pair, 0, 6, 'NORM', True)
    _key(pair, 0, -9, 'TEST')
    strip = _group(front, 0, -18, 56, 21, 'DISPLAY-WIDE')
    for a, name in zip((-18, 0, 18), ('DAY', 'DIM', 'BRT')):
        _key(strip, a, -2, name, name == 'DAY', 14, 10)


def _aft(kit):
    # Follow the two successive slopes on the narrow shoulder beside the seat.
    def shoulder(u, x, d):
        if x <= 3154:
            z = 2236 + (x - 2955)*12/199
        else:
            z = 2248 + (x - 3154)*9/70
        return x, -254 - u, z + 7 + d

    deck = kit.part('AftBank_R', shoulder)
    for start, end in ((2991, 3153.8), (3154.2, 3220)):
        deck.box(0, (start + end)/2, -5.9, 31, end - start, 5, 'frame', 1.8, .5, 2)
    rear = _plate(deck, 0, 3036, 29, 84, narrow=True)
    _dial(rear, 0, -22, 30, 9.5)
    _label(rear, 0, -9, 'DIM')
    _dial(rear, 0, 6, -17, 9.5)
    _key(rear, 0, 25, 'TEST', width=15)
    mid = _plate(deck, 0, 3117, 29, 72, narrow=True)
    for v, lean, tip in ((-20, -.29, 'cap'), (0, .24, 'ivory'), (20, -.22, 'cap')):
        _toggle(mid, 0, v, lean, tip)
    fore = _plate(deck, 0, 3187, 29, 62, narrow=True)
    for v, name in zip((-16, 0, 16), 'ABC'):
        _key(fore, 0, v, name, name == 'A', 16, 12)


def _rail(kit, tag, sign):
    # Use the crown stations from InnerRail. Keep plate breaks at slope changes.
    def sill(u, x, d):
        if x <= 3095:
            z = 2336 + (3095 - x)*17/317
        elif x <= 3310:
            z = 2336 - (x - 3095)*19/215
        else:
            z = 2317 - (x - 3310)*7/117
        return x, sign*317 - u, z + 6 + d

    rail = kit.part('RailInsert_' + tag, sill)

    def insert(start, end):
        centre = (start + end)/2
        rail.box(0, centre, -4, 32, end - start, 5.6, 'paint', 2, .5, 2)
        return _plate(rail, 0, centre, 29, end - start - 2, narrow=True)

    rear = insert(2898, 3018)
    rear.box(0, 0, 1, 14, 88, 2.5, 'darkmetal', 3, .45, 2)
    rear.box(0, 0, 2.45, 10, 82, 1, 'black', 2, .24, 2, tile='groove')
    dial = insert(3022, 3094)
    _dial(dial, 0, -7, -38 if sign > 0 else 23, 10.5)
    _label(dial, 0, -21, 'PANEL', 15)
    _key(dial, 0, 16, 'DIM', width=15)
    mid = insert(3096, 3196)
    bank = insert(3199, 3307)
    if sign > 0:
        # Flush inserts alongside the grip keep the inboard rail edge clear.
        mid.box(0, 0, .45, 16, 71, 1.2, 'panel', 2, .3, 2, tile='groove')
        bank.box(0, 0, .55, 19, 86, 1.5, 'rubber', 2, .3, 2)
        bank.box(0, 0, 1.3, 13, 68, .85, 'panel', 1.6, .18, 2, tile='groove')
        for v in (-38, 38):
            bank.disc(0, v, 1.37, 2, .66, 'darkmetal', 10, .15, tile='slot')
    else:
        for v, lean, tip in ((-30, .18, 'steel'), (-5, -.28, 'cap'), (20, .21, 'red')):
            _toggle(mid, 0, v, lean, tip)
        _label(mid, 0, 34, 'LIGHT', 16)
        for v, name in zip((-33, -12, 9), 'ABC'):
            _key(bank, 0, v, name, name == 'C', 16, 13)
        _toggle(bank, 0, 32, -.19)
    front = insert(3311, 3410)
    for v, lean in ((-27, .28), (0, -.23), (27, .18)):
        _toggle(front, 0, v, lean, 'steel' if v == 0 else 'cap')


def build(kit):
    """Replace the five fixed console meshes in the coordinator's copy."""
    _side(kit, 'L', 1)
    _side(kit, 'R', -1)
    _aft(kit)
    _rail(kit, 'L', 1)
    _rail(kit, 'R', -1)
