"""V27 lower skin, original art in model X,Y. Run with Python -B and an art directory.

Aviation Wall f20533 / f20532 (14:16.397 / .356) show two transverse
joins and a partial oval. f17478 (12:08.978) supports the spacing of
the joins. The stroke breaks, sheen and wear are artistic estimates.
"""
from math import cos, sin, tau
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFilter
from surface_art import BASE, Sheet


FILE = 'V27-lower.png'
BOUNDS = (-5.76, -.84, 3.48, 1.68)
SIZE = (3132, 1512)


def field(sheet):
    # Inset the outline by more than the blur support. Pull back between
    # the centre hatches and the outer strip at |Y|=.414 on both sides.
    edge = [(-5.631, .256), (-5.566, .316), (-5.360, .374),
            (-4.953, .391), (-4.343, .421), (-4.051, .441),
            (-3.988, .387), (-3.535, .387), (-3.459, .445),
            (-2.509, .446)]
    mask = Image.new('L', SIZE)
    points = edge + [(x, -y) for x, y in reversed(edge)]
    pixels = [(round(u / sheet.scale), round(v / sheet.scale))
              for u, v in (sheet.pt(x, y) for x, y in points)]
    ImageDraw.Draw(mask).polygon(pixels, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(8))


def satin(sheet):
    # Subtle changes of paint batch across the joins. Keep the central
    # run clear for the separately modelled accents.
    sheet.poly([(-5.636, -.37), (-5.107, -.37), (-5.091, .02),
                (-5.102, .38), (-5.636, .38)], (166, 134, 128))
    sheet.poly([(-5.085, -.438), (-3.648, -.438), (-3.638, -.079),
                (-4.253, -.118), (-5.09, -.057)], (169, 121, 128))
    sheet.poly([(-4.942, .074), (-4.54, .129), (-3.634, .07),
                (-3.639, .435), (-4.958, .418)], (167, 131, 128))
    sheet.box(-3.134, .027, .991, .795, (170, 125, 128), .038)
    sheet.img = sheet.img.filter(ImageFilter.GaussianBlur(sheet.p * .019))
    sheet.ink = ImageDraw.Draw(sheet.img)

    for x, y, length, radius, weight, drift in (
        (-5.105, .181, -.263, .033, 6, -.003),
        (-5.079, -.046, -.149, .016, 7, .006),
        (-4.784, .092, -.277, .024, -4, .005),
        (-4.464, -.081, -.228, .013, 7, -.004),
        (-4.091, .127, -.32, .027, 5, -.007),
        (-3.642, .278, -.435, .035, 7, .012),
        (-3.621, -.155, -.303, .017, 5, -.004),
        (-3.302, -.209, -.297, .023, -4, .011),
        (-2.897, .264, -.233, .015, 6, -.013),
    ):
        sheet.streak(x, y, length, radius, weight, drift)
        for _ in range(4):
            sheet.streak(x + sheet.r.uniform(-.032, .018),
                         y + sheet.r.uniform(-radius, radius),
                         length * sheet.r.uniform(.27, .96),
                         sheet.r.uniform(.002, .006), sheet.r.uniform(-4, 5),
                         drift * .45)


def joins(sheet):
    # The rear break is soft and rubbed through in places. The stronger
    # forward line falls between the first dark point and the oval.
    for x, width, tone, depth in ((-5.09, .0046, 115, 97),
                                  (-3.636, .0051, 83, 79)):
        path = [(x - .017, -.46), (x - .003, -.226), (x, -.09),
                (x, .128), (x - .004, .277), (x - .018, .461)]
        sheet.line(path, width * 2.6, (153, 139, 123))
        sheet.line(path, width * 1.63, (139, 145, 107))
        sheet.line(path, width, (tone, 154, depth))
        for i in range(-6, 7):
            y = i * .054 + sheet.r.uniform(-.003, .003)
            u = x + .021 - max(0, abs(y) - .155) * .052
            if abs(y) < .049 or sheet.r.random() < .28:
                continue
            r = sheet.r.uniform(.0028, .0051)
            sheet.ellipse(u, y, r, r, (sheet.r.randint(97, 148), 141, 107))
            sheet.streak(u, y, -.039, .005, sheet.r.uniform(2, 8))

    for x, y, span in ((-5.095, -.236, .064), (-5.094, .067, .037),
                       (-5.101, .296, .042), (-3.642, -.224, .071),
                       (-3.64, .114, .058), (-3.647, .312, .031)):
        sheet.line([(x, y), (x + .001, y + span)], .003, (176, 110, 131))

    # Long thin returns visible near the curved edges of the roll view.
    for side in (-1, 1):
        sheet.line([(-5.622, side * .317), (-5.106, side * .343),
                    (-4.49, side * .365), (-3.651, side * .366)],
                   .0036, (129 if side > 0 else 145, 143, 105))
        sheet.line([(-3.651, side * .366), (-3.141, side * .379),
                    (-2.596, side * .408)], .0029, (144, 136, 113))
    sheet.line([(-4.154, .366), (-4.178, .413)], .003, (145, 134, 111))
    # Continue the inherited break just ahead of the V2 relief.
    sheet.line([(-2.584, -.446), (-2.572, -.15), (-2.572, .15),
                (-2.584, .446)], .0036, (130, 138, 101))


def oval(sheet):
    # Worn, almost straight sides. The opening faces +X, with the
    # stronger portion on the aft side in the nose-right roll frames.
    def point(t):
        a = tau * t
        # Flatten the long sides slightly without introducing corners.
        return (-3.46 + .039 * cos(a) * (1 + .25 * sin(a)**2),
                .037 + .066 * sin(a))

    for start, end, width, tone in (
        (.096, .177, .004, 145), (.177, .344, .006, 119),
        (.344, .578, .0067, 111), (.578, .694, .0056, 121),
        (.703, .809, .0048, 135), (.85, .899, .0034, 150),
    ):
        path = [point(start + (end - start) * i / 24) for i in range(25)]
        sheet.line(path, width * 1.95, (155, 135, 125))
        sheet.line(path, width, (tone, 143, 110))
    sheet.streak(-3.471, .102, -.055, .007, 6)


def main(art):
    target = Path(art) / FILE
    sheet = Sheet(BOUNDS, SIZE, 270533)
    satin(sheet)
    joins(sheet)
    oval(sheet)
    sheet.save(target, noise=(1.56, 1.15, .59), rough=1.44)
    extent = field(sheet)
    with Image.open(target) as paint:
        finish = Image.composite(paint, Image.new('RGB', SIZE, BASE), extent)
    finish.putalpha(extent)
    finish.save(target, compress_level=6)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.research/mk1-exterior/art')
