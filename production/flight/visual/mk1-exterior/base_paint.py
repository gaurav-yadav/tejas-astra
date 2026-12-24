"""V10 fixed fin foot. Original side paint in V7 root coordinates.

0100/0104 show a broken line of points just above the port lower join,
with a second short run below the ridge. 0296 and Singapore 5017 support
the low row on the right. 0841 catches bright points on the aft return.
Pitch, interruptions and wear are visual estimates.
"""
from pathlib import Path


FILE = 'V10-base.png'
START = 2.896
TOP = 2.834
SPAN = 3.584
HEIGHT = .384


def row(sheet, start, end, count, skip=(), bright=False):
    """Keep a rhythm through interruptions, with occasional polished rims."""
    rng = sheet.r
    for i in range(count):
        if i in skip:
            continue
        t = i / (count - 1)
        x = start[0] + t * (end[0] - start[0])
        v = start[1] + t * (end[1] - start[1]) + rng.uniform(-.0007, .0007)
        radius = rng.uniform(.0041, .0053)
        if bright and rng.random() < .57:
            sheet.dot(x, v, radius, kind='flush')
            sheet.ellipse(x, v, radius*.808, radius*.773, (232,75,159))
        else:
            sheet.dot(x, v, radius, rng.randint(51, 91), 'small')
        if rng.random() < .13:
            sheet.streak(x + radius, v, rng.uniform(.026, .072), .0026,
                         rng.uniform(4, 10), rng.uniform(-.004, .004))


def flank(sheet, port):
    # Sheet space runs aft and down. The two halves share no brushwork.
    def at(aft, z):
        return aft, TOP - z + (0 if port else HEIGHT)

    # Step around the V04 transverse breaks, V6 flange and short lower ticks.
    row(sheet, at(3.265, 2.601), at(3.405, 2.591), 4)
    row(sheet, at(3.485, 2.566), at(3.831, 2.562), 7, (1, 5))
    row(sheet, at(3.932, 2.564), at(4.382, 2.568), 9, (4,) if port else (2, 6))
    row(sheet, at(4.465, 2.569), at(4.948, 2.558), 10, (3, 8))
    row(sheet, at(5.049, 2.559), at(5.293, 2.565), 6, (2,))

    # Short sections under the fin fillet. Keep the deck's existing pairs
    # at 4.427 and 5.342 and the raised port highlight free of new dots.
    row(sheet, at(3.580, 2.752), at(3.973, 2.742), 6, (2,))
    row(sheet, at(4.057, 2.741), at(4.371, 2.740), 5, (1,) if port else (3,))
    row(sheet, at(4.496, 2.741), at(5.269, 2.750), 12, (3, 7, 8))
    if port:
        row(sheet, at(4.792, 2.607), at(5.287, 2.612), 10, (1, 6))
        row(sheet, at(5.363, 2.615), at(5.591, 2.641), 5, (3,))
    else:
        # Glints trail away towards the fixed cap seam above the V1 ink.
        row(sheet, at(5.717, 2.663), at(6.287, 2.683), 13, (3, 6, 11), bright=True)
        row(sheet, at(5.710, 2.687), at(5.703, 2.746), 4, (2,), bright=True)

    # Broken polish and short pigment drags along existing service breaks.
    for x, z, length in [(3.209, 2.658, .112), (4.429, 2.643, .068),
                         (5.344, 2.724, .049)]:
        v = at(x, z)[1] + sheet.r.uniform(-.005, .005)
        sheet.streak(x, v, length, .018, 9, .003)
        sheet.streak(x, v + .003, length * .64, .0024, 17, .001)
        sheet.streak(x, v - .008, length * .81, .005, -8)
        sheet.line([(x-.008, v), (x-.007, v+.006), (x-.006, v+.009)],
                   .0016, (192, 96, 132))
    if port:
        sheet.streak(*at(3.237, 2.596), .174, .006, -14, .003)
        sheet.streak(*at(3.288, 2.591), .092, .002, 16, .002)
    else:
        sheet.streak(*at(5.719, 2.696), .145, .012, 10, -.004)


def artwork():
    from surface_art import Sheet, BASE
    from PIL import Image, ImageDraw, ImageFilter

    path = Path(__file__).resolve().parents[4] / '.research/mk1-exterior/art' / FILE
    sheet = Sheet((START, 0, SPAN, HEIGHT * 2), (3584, 768), 100104)
    flank(sheet, True)
    flank(sheet, False)
    sheet.save(path, noise=(2.4, 1.7, .84), rough=1.38)

    # Fade grain back to neutral around the side islands, including the
    # gutter sampled by the crown, underside, recess and V1 marking.
    mask = Image.new('L', sheet.img.size)
    pen = ImageDraw.Draw(mask)
    for offset in (0, HEIGHT):
        pen.rectangle((*sheet.pt(3.117, offset+.067),
                       *sheet.pt(6.321, offset+.317)), fill=255)
        pen.rectangle((*sheet.pt(5.729, offset+.196),
                       *sheet.pt(5.875, offset+.317)), fill=0)
        pen.rectangle((*sheet.pt(3.414, offset+.081),
                       *sheet.pt(3.904, offset+.260)), fill=0)
    # The ridge is sculpted on the port half alone.
    pen.polygon([sheet.pt(x, TOP-z) for x, z in (
        (4.306, 2.704), (4.742, 2.735), (5.398, 2.742), (5.681, 2.722),
        (5.397, 2.652), (5.047, 2.633), (4.794, 2.634))], fill=0)
    mask = mask.resize(sheet.size, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(9))
    with Image.open(path) as painted:
        result = Image.composite(painted, Image.new('RGB', sheet.size, BASE), mask)
    result.save(path, compress_level=7)


def apply():
    import bpy
    import coating

    base = bpy.context.scene.objects['SM_TJ_FinBase']
    assert base.parent.name == 'TJ • Root' and base.data.users == 1
    assert base.data.materials[0].name == 'M_TJ_Airframe'
    image = coating.texture('TJ • V10 • Fin base', FILE)

    def project(ob):
        def mapping(face, points):
            if face.material_index or abs(face.center.y) < .090 or face.center.z < 2.475:
                return [(.01, .5)] * len(points)
            offset = 0 if face.center.y > 0 else HEIGHT
            return [((-p.x - START) / SPAN,
                     1 - (min(TOP - p.z, HEIGHT - .008) + offset) / (2 * HEIGHT))
                    for p in points]
        return mapping

    return coating.seat_rows([base], 'V10Base', image, project,
                             predicate=lambda ob, i: i == 0,
                             contrast=.988, rough=.623, relief=.0034, strength=.418)


if __name__ == '__main__':
    artwork()
