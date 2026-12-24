"""V11 tail paint. Run offline for the sheet, call apply() after base_paint.

Mk1 0100/0101 show two small interrupted outlines on the port return.
0841 supports dark breaks on the right. Their register, the division of
ink across the join and the faint upper impression are art estimates.
"""
from math import atan2, dist
from pathlib import Path


FILE = 'V11-end.png'
HALF = .480
CENTER = 2.694
COLS = 17
ROWS = 21


def impression(sheet, x, y, width, height, port):
    """A thin broken square with a short fork at its trailing edge."""
    edge = 66 if port else 92
    sheet.box(x, y, width+.006, height+.006, (177, 117, 138), .005)
    sheet.box(x, y, width+.003, height+.003, (edge, 160, 69), .0035)
    sheet.box(x, y, width-.002, height-.002, (159, 145, 119), .002)
    # The rim catches light along short sections of the recessed paint.
    left = x - width/2
    right = x + width/2
    sheet.line([(left+.002, y-.008), (left+.002, y+.010)],
               .0015, (179, 88, 145))
    sheet.line([(x-.009, y+height/2), (x+.004, y+height/2)],
               .002, (105, 137, 91))
    sheet.line([(right, y-.006), (right, y+.005)], .005, (156, 109, 133))
    sheet.poly([(right-.013, y+.001), (right+.007, y-.002),
                (right+.006, y+.004), (right-.004, y+.006)],
               (edge, 155, 80))
    sheet.line([(right-.005, y+.004), (right-.001, y+.017),
                (right+.012, y+.018)], .004, (edge, 147, 67))
    sheet.line([(right+.006, y-.006), (right+.015, y-.005)],
               .003, (94, 164, 85))
    sheet.line([(right-.003, y-.016), (right-.006, y-.006)],
               .004, (edge, 151, 80))
    sheet.box(right+.008, y+.001, .009, .005, (156, 75, 161), .001)


def flank(sheet, port):
    # Each side runs forward to aft, then down around the curved skin.
    # Keep the existing V1 ochre arc and both V10 rows forward of this field.
    x = 0 if port else HALF
    sheet.line([(x-.005, -.154), (x-.005, .196)], .006, (155, 144, 119))
    sheet.line([(x-.005, -.138), (x-.005, .178)], .002, (116, 151, 87))
    sheet.line([(x+.002, -.135), (x+.002, .167)], .003, (163, 106, 137))
    sheet.line([(x-.164, -.007), (x-.084, -.005), (x-.065, -.005)],
               .0019, (109, 149, 88))
    sheet.line([(x-.136, -.009), (x-.067, -.007)], .001, (176, 114, 135))

    # The fork used to extend over the cut and read as a stray dash
    # on the cap. Leave a short quiet space before the rim in either pose.
    if port:
        impression(sheet, x-.047, .004, .037, .034, True)
        impression(sheet, x-.048, .113, .035, .039, True)
    else:
        impression(sheet, x-.046, .007, .032, .031, False)
        impression(sheet, x-.043, .124, .031, .033, False)

    # Broad change in sheen on the turn. Keep glints in the light response.
    y = -.102 if port else -.110
    sheet.ellipse(x+.009, y, .012, .029, (165, 113, 124))
    sheet.ellipse(x+.010, y, .009, .026, (167, 88, 133))
    sheet.line([(x+.016, y+.014), (x+.013, y+.022), (x+.005, y+.026)],
               .002, (132, 140, 103))
    sheet.box(x+.004, y-.010, .008, .011, (171, 61, 154), .002)
    if not port:
        sheet.line([(x-.007, -.141), (x-.006, -.086)], .005, (97, 154, 81))
        sheet.box(x-.006, -.099, .007, .013, (174, 73, 151), .002)

    # Low paint edge curls under the rounded end. Break up the long stroke
    # before it reaches the existing dark centre split.
    edge = [(x-.157, .171), (x-.061, .172), (x-.012, .172)]
    moving = [(x+.010, .173), (x+.022, .175), (x+.052, .184), (x+.072, .195)]
    sheet.line(moving, .008, (149, 150, 112))
    sheet.line(moving, .003, (97, 154, 88))
    sheet.line(edge, .009, (143, 151, 110))
    sheet.line(edge, .004, (88, 163, 76))
    sheet.line([(x-.111, .167), (x-.016, .168)],
               .0018, (178, 96, 143))
    sheet.line([(x+.026, .176), (x+.040, .180)], .003, (123, 127, 98))


def artwork():
    from PIL import Image
    from surface_art import Sheet

    path = Path(__file__).resolve().parents[4] / '.research/mk1-exterior/art' / FILE
    sheet = Sheet((-.24, -.24, 2*HALF, HALF), (2048, 1024), 1100)
    flank(sheet, True)
    flank(sheet, False)
    # Preserve the exact neutral RGB triplet outside the painted strokes.
    sheet.img.resize(sheet.size, Image.Resampling.LANCZOS).save(path, compress_level=7)


def uv(aft, down, port):
    offset = 0 if port else HALF
    return ((aft+.24+offset)/(2*HALF), .5-down/HALF)


def around(point):
    return .15 * atan2(CENTER-point.z, abs(point.y))


def closed_uv(ob, port):
    """Unroll each closed skin row from the fixed join towards the split."""
    vertices = ob.data.vertices
    assert len(vertices) == 2*ROWS*COLS
    result = {}
    for row in range(ROWS):
        rim = (row+1)*COLS-1
        down = around(vertices[rim].co)
        aft = 0.
        for i in range(rim, rim-COLS, -1):
            if i != rim:
                aft += dist(vertices[i].co, vertices[i+1].co)
            result[i] = uv(aft, down, port)
    return result


def apply():
    import bpy
    import coating

    objects = bpy.context.scene.objects
    base = objects['SM_TJ_FinBase']
    assert base.data.materials[0].name == 'M_TJ_V10Base_Airframe'
    assert base.data.uv_layers.get('UV_V10Base') is not None
    targets = [base]
    charts = {}
    for side in 'LR':
        closed = objects['SM_TJ_V1_ChuteClosed_' + side]
        opened = objects['SM_TJ_V1_ChuteOpen_' + side]
        chart = closed_uv(closed, side == 'L')
        for ob in (closed, opened):
            assert ob.data.materials[0].name == 'M_TJ_V1_ChuteSkin'
            assert len(ob.data.vertices) == 2*ROWS*COLS
            charts[ob.name] = chart
            targets.append(ob)

    def project(ob):
        def mapping(face, points):
            if face.material_index:
                return [(.01, .5)] * len(points)
            if ob == base:
                if face.center.x > -6.19:
                    return [(.01, .5)] * len(points)
                port = face.center.y > 0
                return [uv(max(-.21, -p.x-6.380), around(p), port) for p in points]
            return [charts[ob.name][i] for i in face.vertices]
        return mapping

    image = coating.texture('TJ • V11 • End paint', FILE)
    return coating.seat_rows(targets, 'V11End', image, project,
                             predicate=lambda ob, i: i == 0,
                             contrast=.97, rough=.59, relief=.0024, strength=.36)


if __name__ == '__main__':
    artwork()
