"""C09 test returns beneath the fixed V81 side panels. Model mm."""

from math import cos, pi, sin


def _outline(inset, height):
    # Follow the combined footprint of the two C06 rails. Offset each arc
    # about its own centre so the long sides stay straight through the roll.
    radius = 3.5
    for corner, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for step in range(7):
            angle = (corner + step / 6) * pi / 2
            x = 3310 + sx * (69 - radius) + (radius - inset) * cos(angle)
            y = 226.65 + sy * (43.15 - radius) + (radius - inset) * sin(angle)
            yield x, y, height


def build(kit):
    # Heights relative to the Sidebox crown. The single continuous shelf
    # buries the C08 tray edges (+4.6) and seats the plates (+8). The depth
    # and rolled edge are visual estimates based on the old return sections.
    profile = (
        (1.1, -5.1), (.55, -4.95), (.15, -4.55), (0, -4),
        (0, 6.1), (.09, 6.56), (.35, 6.95), (.74, 7.21), (1.2, 7.3),
    )
    for side, sign, finish in (('L', 1, 'paint'), ('R', -1, 'oxide')):
        def deck(x, y, height, sign=sign):
            return x, sign * y, 2264 + (x - 3290) * .065 + height

        part = kit.part('SM_TJ_In_ConsoleReturn_' + side, deck)
        part.rows([_outline(inset, height) for inset, height in profile],
                  finish, smooth=True)

        # Retain only the two existing heads in the transverse panel gap.
        for y in (191, 259):
            part.disc(3305, y, 7.55, 1.6, .9, 'steel', n=16, b=.18, tile='slot')
