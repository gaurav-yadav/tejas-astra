"""V65 fixed Body. Original colour, gloss and local height edits to V22."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageFilter


def main(art):
    with Image.open(art / "V22-keel.png") as source:
        if source.mode != "RGBA" or source.size != (3072, 2304):
            raise ValueError("Expected the V22 RGBA keel sheet")
        pixels = np.array(source)

    # keel_marks.py root XY at 1200 pixels per unit. Work only in the
    # occupied detail area, then commit through the original coverage.
    patch = pixels[516:1788, 600:2256]
    y, x = np.ogrid[516:1788, 600:2256]
    x = (x + .5) / 1200 - .50
    y = (y + .5) / 1200 - .96
    paint = patch[:, :, :2].astype(np.float32)
    soft = np.array(Image.fromarray(patch[:, :, :3]).filter(
        ImageFilter.GaussianBlur(2.2)), dtype=np.float32)[:, :, :2]

    def dab(cx, cy, width, height, slope=0):
        dx = x - cx
        dy = y - cy - slope * dx
        return np.maximum(0, 1 - (dx / width)**2 - (dy / height)**2)**2

    def rub(mask, value, roughness):
        paint[:, :, 0] += mask * value
        paint[:, :, 1] += mask * roughness

    # f20533/35: lose parts of the thin rim in the surrounding satin.
    # The exact breaks and the little scuffs are provisional.
    rim = np.hypot(x - .795, y + .001)
    band = np.maximum(0, 1 - ((rim - .036) / .011)**2)
    wear = (.74 * dab(.777, -.029, .036, .021)
            + .57 * dab(.826, .017, .019, .031)
            + .38 * dab(.789, .035, .022, .013))
    paint += (soft - paint) * (band * (.22 + wear))[:, :, None]
    rub(band * wear, 12, -23)
    rub(dab(.771, .006, .074, .026, -.19), -6, 10)
    rub(dab(.815, -.022, .044, .006, .31), 13, -14)
    rub(dab(.728, .033, .048, .004, -.07), 7, -9)

    # Keep the stroke and four separate cores at their V22 centres.
    stroke = dab(.518, .007, .121, .063)
    paint += (soft - paint) * (.71 * stroke[:, :, None])
    rub(dab(.478, .013, .026, .009, .44), 18, -8)
    for u, v, fade in ((.881, .011, .46), (.902, -.011, .29),
                       (.924, .012, .38), (.902, .034, .56)):
        spot = dab(u, v, .021, .019)
        paint += (soft - paint) * (.84 * spot[:, :, None])
        rub(dab(u + .004, v - .002, .012, .009, -.3), 47 * fade, -13)

    # Broken returns on existing heads. f17478 and f20541 show how
    # quickly these fade across the roll. No inferred relief.
    for u, v, strength in (
        (.310, -.086, 83), (.330, .102, 41), (.461, -.047, 52),
        (.527, -.016, 34), (.561, .033, 47), (.553, -.216, 48),
        (.724, -.217, 39), (.869, .221, 23), (.816, .125, 33),
        (.097, -.187, 44), (.626, .229, 29),
    ):
        rub(dab(u, v, .012, .010), 9, -18)
        rub(dab(u - .004, v - .004, .008, .004, .27), strength, -52)
        rub(dab(u + .002, v - .006, .003, .005), strength * .48, -24)

    # Confine the two unequal polished flecks to the interior strips.
    raised = patch[:, :, 2] > 160
    rub(raised * dab(1.089, -.168, .012, .003, .12), 33, -39)
    rub(raised * dab(1.083, .159, .008, .004, -.15), 19, -27)

    # In the 14:16 bank the first ring flashes across one sector. A
    # complete dark slot and a heavy rim made it look like an oversize screw.
    # Break the line with two unequal brushed patches. The raised field
    # stays clear of the pair of tapered marks farther forward.
    relief = patch[:, :, 2].astype(np.float32)
    u = x - .327
    v = y - .012
    d = np.hypot(u, v)
    span = np.clip((.048 - d) / .016, 0, 1)
    sector = dab(.341, .018, .043, .039, -.17)
    scuff = dab(.301, -.005, .025, .011, .43)
    pull = (span * (.36 + .44 * sector + .11 * scuff))[:, :, None]
    paint += (soft - paint) * pull
    relief += (128 - relief) * (.83 * span + .11 * scuff)
    paint[:, :, 0] += (168 - paint[:, :, 0]) * span * .39
    rub(sector, 33, -26)
    rub(dab(.335, .023, .012, .006, .35), 52, -18)
    rub(scuff, 25, -21)
    rub(dab(.306, .016, .006, .005), 21, -17)

    # Reduce repeated bright angles in the V22 field. The frames support a
    # few isolated flashes more strongly than a repeated pattern.
    for i, (cx, cy) in enumerate(((.071, -.513), (.618, -.219),
                                 (.653, -.183), (.224, -.365),
                                 (.352, -.043), (1.225, -.177),
                                 (1.353, .075), (1.042, -.204))):
        r = np.hypot((x - cx) / .019, (y - cy - .005) / .024)
        brush = np.clip(2 - 2*r, 0, 1) * np.clip((paint[:, :, 0] - 184)/30, 0, 1)
        warm = (.87, .32, .84, .63, .82, .74, .58, .78)[i]
        paint[:, :, 0] += (174 - paint[:, :, 0]) * brush * warm
        paint[:, :, 1] += (114 - paint[:, :, 1]) * brush * warm
        relief += (128 - relief) * brush * .71
    rub(dab(.622, -.210, .021, .010, -.12), 73, -42)
    rub(dab(.628, -.190, .006, .007), 28, -24)
    # Broken flecks instead of pristine margins around the two small patches.
    for i, (cx, cy) in enumerate(((.187, -.409), (.238, .469))):
        r = np.hypot((x-cx)*.93, y-cy)
        brush = np.clip((.041-r)/.021, 0, 1)
        relief += (128-relief)*brush*.43
        shade = dab(cx-.01, cy+.016, .024, .034, -.48)
        rub(shade, -17, 5)
        rub(dab(cx-.012, cy-.018, .013, .007, -.36), 37, -30)
        for j in (-1, 1):
            for k in (-1, 0, 1):
                rub(dab(cx+j*.056-.003, cy+k*.044-.003, .009, .005, j*.44),
                    (65 if not i else 27) + 12*j*k, -27)
    rub(dab(.188, -.365, .049, .013, .03), 38, -31)
    rub(dab(.186, -.344, .027, .014, -.55), -28, 11)
    rub(dab(.174, -.358, .013, .005), 46, -15)
    rub(dab(.216, -.366, .027, .011, .25), -28, 14)
    rub(dab(.162, -.373, .019, .012, .25), -23, 26)
    rub(dab(.224, .422, .021, .008, -.56), 20, -15)

    allowed = (patch[:, :, 3] == 255) & (x > -.13) & (x < 1.50) & (abs(y) < .53)
    patch[:, :, :2][allowed] = np.clip(np.rint(paint[allowed]), 0, 255)
    patch[:, :, 2][allowed] = np.clip(np.rint(relief[allowed]), 0, 255)
    Image.fromarray(pixels).save(art / "V65-patina.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
