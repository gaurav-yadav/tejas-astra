"""Original V32 lower aft paint. Run with Python -B and an art directory.

Aviation Wall f20530/33/35 (14:16 roll) guide the quiet field and broken
rim detail. f17478 (12:08.98) supports the transverse breaks. The return
length, individual heads, sheen and differences between sides are estimates.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFilter

from surface_art import BASE, Sheet


FILE = 'V32-flank.png'
SIZE = (3072, 1920)
BOUNDS = (-5.84, .24, 3.072, 1.92)
PITCH = .96


def coverage(sheet):
    # Suppress only the two older outlines crossing the opening and
    # the turn, plus a margin below the latter to catch its baked relief.
    # Retain neighboring access covers and the broken run of small heads.
    surround = [(-5.69, .39), (-4.45, .401), (-3.78, .318),
                (-3.302, .342), (-3.135, .588), (-3.165, 1.03),
                (-5.69, 1.03)]
    grille = [(-5.206, .441), (-5.033, .447), (-4.907, .564),
              (-4.628, .598), (-4.629, .856), (-4.844, .932),
              (-5.174, .929), (-5.212, .767)]
    turn = [(-4.221, .460), (-4.104, .436), (-4.032, .349),
            (-3.496, .334), (-3.435, .476), (-3.538, .647),
            (-3.701, .68), (-3.75, 1.055), (-4.177, 1.055),
            (-4.208, .816)]
    bridge = [(-5.126, .403), (-4.66, .393), (-4.32, .388), (-3.686, .341),
              (-3.329, .365), (-3.18, .412), (-3.261, .497),
              (-3.762, .5), (-4.222, .486), (-4.883, .492)]
    mask = Image.new('L', SIZE)
    draw = ImageDraw.Draw(mask)
    for offset in (0, PITCH):
        for line, weight in ((surround, 103), (grille, 255), (turn, 255), (bridge, 255)):
            points = [sheet.pt(x, d + offset) for x, d in line]
            draw.polygon([(u // sheet.scale, v // sheet.scale) for u,v in points],weight)
    return mask.filter(ImageFilter.GaussianBlur(16))


def finish(sheet, offset):
    # Adjacent paint batches. Broad satin changes carry most of the variation.
    sheet.box(-5.47, .72 + offset, .724, .79, (166, 133, 128))
    sheet.box(-3.32, .72 + offset, .668, .79, (169, 124, 128))
    sheet.poly([(-5.108, .38 + offset), (-3.654, .38 + offset),
                (-3.654, .55 + offset), (-4.21, .565 + offset),
                (-5.108, .618 + offset)], (168, 125 if offset else 131, 128))

    for x, d, length, radius, weight, drift in (
        (-5.102, .505, -.287, .028, 5, -.006),
        (-5.187, .666, -.332, .046, 6, .012),
        (-5.174, .831, -.193, .018, 4, .006),
        (-4.663, .588, -.304, .017, -3, .004),
        (-4.403, .868, -.375, .025, 5, -.013),
        (-3.653, .537, -.202, .021, 4, .003),
        (-3.647, .895, -.435, .034, 5, .012),
        (-3.293, .643, -.266, .025, -3, .005),
    ):
        d += offset + sheet.r.uniform(-.008, .008)
        sheet.streak(x, d, length, radius, weight, drift)
        for _ in range(3):
            sheet.streak(x + sheet.r.uniform(-.024, .012),
                         d + sheet.r.uniform(-radius, radius),
                         length * sheet.r.uniform(.28, .88),
                         sheet.r.uniform(.003, .007),
                         sheet.r.uniform(-3, 4), drift * .6)


def edges(sheet, offset):
    def join(points, width, tone, depth):
        path = [(x, d + offset) for x, d in points]
        sheet.line(path, width * 2.1, (157, 135, 123))
        sheet.line(path, width, (tone, 145, depth))

    # Continue V27 up to the grille and around the forward corner.
    # Stop short of the fairing and leave the pointed recess to its own layer.
    join([(-5.105, .399), (-5.108, .503), (-5.106, .561)], .0045, 117, 99)
    join([(-5.106, .561), (-5.106, .596)], .003, 144, 115)
    join([(-3.648, .296), (-3.654, .521), (-3.662, .54),
          (-3.693, .544), (-4.111, .553)], .0036, 117, 103)
    join([(-4.111, .553), (-4.145, .555), (-4.168, .578),
          (-4.192, .612), (-4.197, .644)], .003, 125, 111)
    join([(-4.197, .644), (-4.203, .716), (-4.206, .784)], .0027, 141, 114)
    for x, d in ((-5.086,.477),(-5.088,.555),(-4.923,.58),
                 (-4.733,.575),(-4.405,.566),(-4.193,.558),
                 (-4.173,.633),(-4.177,.719),(-4.185,.813),
                 (-3.814,.586),(-3.818,.677),(-3.816,.835),
                 (-3.63,.388),(-3.634,.441),(-3.631,.493)):
        sheet.dot(x,d+offset,.0045,87,'small')
        sheet.streak(x,d+offset,-.045,.003,sheet.r.uniform(3.,7.))
    # Carry the belly joint across the narrow overlap of the two maps.
    join([(-4.543, .406), (-4.113, .382), (-3.752, .364), (-3.648, .354),
          (-3.456, .362), (-3.208, .359)], .003, 145, 112)
    join([(-4.22, .555), (-4.442, .567), (-4.549, .575)], .0025, 147, 115)

    # Thin return beneath the ledge. The long span seen in the roll is
    # mostly wing, so keep only a short turn ahead of the triangle here.
    join([(-5.689, .906), (-5.437, .897), (-5.206, .89),
          (-5.17, .879)], .003, 133, 107)
    join([(-4.596, .885), (-4.487, .901), (-4.32, .915)], .0025, 143, 116)
    # Match the end of the V32 underside wing boundary at the overlap.
    join([(-3.840, 1.016), (-3.840, .954), (-3.84, .867),
          (-3.84, .756), (-3.839, .666)], .0048, 96, 95)
    join([(-3.839, .666), (-3.837, .614)], .0045, 104, 101)
    join([(-3.837, .614), (-3.836, .563), (-3.839, .553),
          (-3.848, .547)], .0041, 109, 100)

    # The sun rakes a broken row just below the right fairing in f20530.
    # Keep the opposite, shaded run quieter. Locations are visual estimates.
    for j in range(10):
        if (j in (0, 3, 8) and not offset) or j == 1:
            continue
        x = -4.852 + .067 * j
        d = .533 - .012 * j / 9 + offset + sheet.r.uniform(-.0015, .0015)
        r = sheet.r.uniform(.0049, .0067)
        ink = sheet.r.randint(65, 93) if offset else sheet.r.randint(94, 118)
        sheet.dot(x, d, r, ink, 'small')
        if j in (2, 5, 7, 9):
            sheet.ellipse(x - r*.14, d + r*.35, r*.6, r*.26, (182, 85, 128))
        sheet.streak(x, d, sheet.r.uniform(-.102, -.042), .006,
                     sheet.r.uniform(3., 9.), -.002)
    for j in (0, 1, 2, 4, 5):
        x = -4.855 + .049*j
        d = .866 - .004*j + offset
        sheet.dot(x, d, .0048, 85 if offset else 108, 'flush')
        sheet.streak(x, d, -.075, .004, sheet.r.uniform(3., 8.), .003)
    sheet.streak(-4.293, .58+offset, -.182, .013, 7., .008)
    sheet.streak(-4.215, .523+offset, -.389, .009, -6., .004)

    # Broken arcs around the painted rim. Vary the surviving heads per side.
    for x, d in [(-5.232, .759), (-5.226, .825), (-5.194, .869),
                 (-5.093, .886), (-4.944, .888), (-4.893, .889),
                 (-4.681, .889), (-4.578, .886), (-4.523, .89),
                 (-4.401, .898), (-4.366, .89), (-4.339, .867)]:
        if sheet.r.random() < .21:
            continue
        d += offset + sheet.r.uniform(-.002, .002)
        radius = sheet.r.uniform(.003, .0046)
        sheet.ellipse(x, d, radius, radius, (148, 139, 114))
        sheet.ellipse(x, d, radius * .56, radius * .56,
                      (sheet.r.randint(164, 181), 119, 132))
        sheet.streak(x, d, -.042, .004, sheet.r.uniform(2, 6))


def main(art):
    target = Path(art) / FILE
    sheet = Sheet(BOUNDS, SIZE, 320533)
    for offset in (0, PITCH):
        finish(sheet, offset)
    sheet.img = sheet.img.filter(ImageFilter.GaussianBlur(sheet.p * .016))
    sheet.ink = ImageDraw.Draw(sheet.img)
    for offset in (0, PITCH):
        edges(sheet, offset)
    sheet.save(target, noise=(1.08, .76, .38), rough=1.42)
    mask = coverage(sheet)
    with Image.open(target) as paint:
        output = Image.composite(paint, Image.new('RGB', SIZE, BASE), mask)
    output.putalpha(mask)
    output.save(target, compress_level=6)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.research/mk1-exterior/art')
