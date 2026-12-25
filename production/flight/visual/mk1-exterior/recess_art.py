"""V57 fixed inner wall, original packed paint data for the shared strip.

Local References/Mk1-fZs1dI_lHNo/detail/f05347.jpg and f05350.jpg
(03:43.01 and 03:43.14) show the same raised starboard view. A short row
above the dark patch, closer marks at its shoulders and a vertical break
forward of it read in both frames. The second view shows more of a pale
edge stepping down toward photo right. The silver diagonal hides its
continuation. Counts, wear, far ends and reuse on port are provisional.
wide52/troughR.png and silverR.png give the model view for comparison.

Sheet coordinates in thousandths of model units, forward to aft and
top to bottom. The opening and rim belong to the model. Keep detail
outside the ellipse centred at (266.4, 42.5) with radii 39 and 31.5,
plus two units of clearance. No image inputs or lighting baked in.
"""
import sys
from pathlib import Path

from surface_art import Sheet


def plates(sheet):
    # Restrained changes in satin finish across the upright joins.
    for start, end, paint in (
        (0, 65, (166, 132, 128)),
        (65, 154, (170, 125, 128)),
        (154, 216, (174, 124, 128)),
        (216, 322, (168, 128, 128)),
        (322, 370, (165, 133, 128)),
    ):
        sheet.box((start + end) / 2, 42.5, end - start, 85, paint)

    # Descending toward photo right (decreasing U). A rubbed upper
    # margin and a fine inset line keep the band readable in grazing light.
    band = [(195, 47), (157, 51), (136, 58), (64, 62), (0, 64)]
    sheet.poly(band + [(0, 85), (195, 85)], (163, 135, 128))
    sheet.line(band, 2.6, (178, 108, 134))
    sheet.line(band, .68, (143, 144, 111))
    for x, stop in ((65, 85), (154, 52), (216, 85), (322, 85)):
        join = [(x, 0), (x, stop)]
        sheet.line(join, 2.4, (176, 116, 135))
        sheet.line(join, 1.35, (146, 141, 117))
        sheet.line(join, .65, (111, 153, 86))


def marks(sheet):
    # Shallow painted buttons. Vary the polish independently of the
    # surrounding paint and keep the small centres soft at reduced size.
    def button(x, y, radius):
        polish = sheet.r.randint(0, 18)
        sheet.ellipse(x, y, radius, radius, (89, 151, 91))
        face = radius * .69
        sheet.ellipse(x, y, face, face, (131 + polish, 118 - polish, 143))
        sheet.ellipse(x, y, face * .54, face * .54, (152 + polish, 105, 160))

    for x in (225, 246, 267, 289, 310):
        button(x, 5.75, 2.02)
    for x, y in ((231, 13), (241, 9), (293, 10), (303, 14)):
        button(x, y, 1.82)
    for x in (220, 312):
        for y in (15, 28, 42, 56, 70):
            button(x, y, sheet.r.uniform(1.45, 1.8))

    # Looser grouping along the visible forward band.
    for x, y in ((341, 14), (194, 14), (180, 39), (126, 69),
                 (93, 67), (73, 42), (73, 55), (73, 69), (32, 71)):
        button(x, y, 2.15)


def main(folder):
    sheet = Sheet((0, 0, 370, 85), (1536, 360), seed=5704)
    plates(sheet)
    marks(sheet)
    for x, y, length, width, weight, drift in (
        (65, 16, 39, 3, 7, 1),
        (93, 67, 28, 2, 9, -2),
        (154, 49, 33, 4, 6, -3),
        (194, 14, 19, 2, 8, 1),
        (322, 72, 36, 3, 8, 2),
    ):
        sheet.streak(x, y, length, width, weight, drift)
    sheet.save(folder / 'V57-inner.png', noise=(3.1, 2.0, 1.04), rough=1.23)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
