"""V13 moving nose covers. Original RGB finish for the front outer faces.

Mk1 f20532 / f20535 show a quiet long field with two isolated dark points.
f01134 resolves the darker spot and softer print on one hanging plate.
The separate child meshes carry only the legible graphic symbols. Placement, side and paint response are
provisional. Generate with Python -B, then call apply() on a fresh offline copy.
"""
from pathlib import Path


FILE = 'V13-chin.png'
BOUNDS = (1.93, -.024, 2.28, .64)
SIZE = (2736, 768)
ROW = .32


def legend(sheet, offset):
    """Re-draw the legible fragments. Unresolved numbers remain broken strokes."""
    from PIL import Image, ImageDraw, ImageFont
    s = sheet.p
    # Write upright as seen at the side of the hanging panel. When
    # stowed, the two blocks consequently face away from one another.
    def print_row(label, x, y, w, h, value=28):
        font = ImageFont.load_default(size=72)
        temp = Image.new('L', (935, 110))
        pen = ImageDraw.Draw(temp)
        pen.text((4, 2), label, font=font, fill=255, stroke_width=1)
        stamp = temp.crop(temp.getbbox()).resize(
            (round(w*s), round(h*s)), Image.Resampling.LANCZOS)
        stamp = stamp.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        if not offset:
            stamp = stamp.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        sheet.img.paste((value, 139, 128), sheet.pt(x-w/2, offset+y-h/2), stamp)
    direction = 1 if offset else -1
    start = 2.694 - direction*.092
    # Distinct row widths and an indented line as in f01134. Where
    # numbers would be, leave quiet blank rules. The graphic is a
    # livery element with no service data. Unit glyphs are visual readings.
    def word(y, x, text, w, h=.00955):
        print_row(text, start+direction*(x+w*.5), y, w, h)
    def blanks(y, bounds):
        for a,b in bounds:
            sheet.box(start + direction*(a+b)*.5, offset+y-.001,
                      b-a, .00215, (51, 138, 128), .00038)
    word(.131, 0., 'TYRE SLIP', .083)
    blanks(.131, [(.09,.106)])
    word(.130, .109, 'mm', .025, .0073)
    word(.116, 0., 'TYRE PR.', .075)
    blanks(.116, [(.082,.109),(.116,.121),(.128,.155)])
    word(.116, .159, 'bar', .025)
    word(.100, .079, '(', .004, .0107)
    blanks(.101, [(.088,.107),(.113,.118),(.124,.147)])
    word(.100, .151, 'psi', .021, .0112)
    word(.100, .177, ')', .004, .0107)
    word(.084, 0., 'SHOCK ABSORBER PR.', .174)
    for y, title, x in ((.069, 'LP', .117), (.054, 'HP', .087)):
        word(y, 0., title, .019)
        word(y, .023, '-', .0056, .00185)
        blanks(y, [(.032,x-.042), (x-.037,x-.032), (x-.027,x-.006)])
        word(y-.001, x, 'kg/cm', .046, .01075)
        word(y+.0024, x+.048, '2', .0049, .0062)
    print_row('N', 2.567-direction*.0035, .088, .0087, .0096)
    print_row('2', 2.567+direction*.0054, .084, .0055, .0070, 41)
    # Blue-grey edge in f01134. Degree of shadow versus paint unknown.
    sheet.box(2.697, offset+.2025, .426, .013, (133, 141, 128))


def artwork():
    from PIL import ImageDraw, ImageFilter
    from surface_art import Sheet

    sheet = Sheet(BOUNDS, SIZE, 1320532, scale=3)
    # Both small plates share the leaf grey with a little extra satin.
    # Keep the colour changes broad under the existing separate V1 marks.
    for offset in (0, ROW):
        sheet.box(2.655, offset + .104, .368, .245, (172, 122, 128))
        sheet.poly([(2.899, offset - .010), (3.226, offset - .010),
                    (3.391, offset + .105), (3.112, offset + .122),
                    (2.899, offset + .094)], (166, 136, 128))
        sheet.box(4.130, offset + .135, .067, .313, (165, 138, 128))
        sheet.box(3.544, offset + .265, 1.273, .024, (164, 140, 128))
    sheet.img = sheet.img.filter(ImageFilter.GaussianBlur(sheet.p * .011))
    sheet.ink = ImageDraw.Draw(sheet.img)

    # A broken sheen along the existing edges. Avoid tracing the full split.
    for offset in (0, ROW):
        for x, y, length in ((2.525, .197, .061), (2.746, .009, .043),
                             (2.974, .263, .114), (3.688, .264, .072),
                             (3.952, .007, .121)):
            x += sheet.r.uniform(-.013, .013)
            y += offset + sheet.r.uniform(-.001, .001)
            sheet.line([(x, y), (x + length, y)], .0024, (177, 105, 131))
        sheet.streak(2.509, offset + .184, .085, .009, 8)
        sheet.streak(2.948, offset + .248, .157, .014, 7)
        sheet.streak(4.139, offset + .040, -.104, .019, 6)

        # A narrow dark run and a quieter opposite edge in both frames.
        # Taper the two runs to meet the width of the marked little pair.
        a = [(2.928, offset+.207), (3.067, offset+.209),
             (3.812, offset+.215), (4.156, offset+.216)]
        sheet.trace(a, .0050 if not offset else .0031,
                    18 if not offset else 69, 32, 177)
        # Short paint strokes on the narrow shoulders of the rear strip.
        ink = (65 if offset else 41, 141, 129)
        sheet.box(2.211, offset+.170, .102, .0061, ink, .001)
        sheet.box(2.248, offset+.171, .005, .0074, (112, 130, 127))
        sheet.box(2.177, offset+.171, .003, .0074, (89, 138, 129))
        legend(sheet, offset)

    # One point off to the side and one near the forward centre join.
    # The adjacent frames do not resolve a matching pair on the far half.
    for x, y, radius in ((3.554, ROW + .179, .008), (4.036, .014, .0065)):
        sheet.ellipse(x, y, radius * 1.6, radius * 1.6, (154, 139, 125))
        sheet.ellipse(x, y, radius, radius, (91, 143, 92))
        sheet.ellipse(x, y, radius * .67, radius * .67, (54, 135, 76))
        sheet.streak(x - .012, y, -.049, .005, 10)

    path = Path(__file__).resolve().parents[4] / '.research/mk1-exterior/art' / FILE
    sheet.save(path, noise=(1.9, 1.2, .58), rough=1.75)


def project(ob):
    # V9 mesh-local coordinates already describe the closed paint layout.
    # The short pair hangs open at f1. Its root-space Y would collapse the UV.
    x, y, width, height = BOUNDS
    offset = ROW if ob.name.endswith('_R') else 0

    def mapping(face, points):
        return [((p.x - x) / width, 1 - (abs(p.y) + offset - y) / height)
                for p in points]

    return mapping


def apply():
    import bpy
    import coating

    scene = bpy.context.scene
    assert bpy.app.background and scene.frame_current == 1 and not scene.frame_subframe
    objects = []
    for part, source in (('FrontDoor', 'M_TJ_V1_NosePanel'), ('FrontLeaf', 'M_TJ_DoorPaint'),
                         ('FrontReturn', 'M_TJ_DoorPaint'), ('FrontShoulder', 'M_TJ_DoorPaint')):
        for side in 'LR':
            ob = scene.objects['SM_TJ_' + part + '_' + side]
            assert ob.data.users == 1 and ob.material_slots[0].link == 'DATA'
            assert ob.data.materials[0].name == source and 'UV_V13Chin' not in ob.data.uv_layers
            objects.append(ob)

    image = coating.texture('TJ • V13 • Chin coat', FILE)
    record = coating.seat_rows(objects, 'V13Chin', image, project,
                               contrast=.885, rough=.58, relief=.0018, strength=.26)
    # The dot and bars are separate. Reduce contrast beneath
    # them by matching the lifted V1 pigment to the long covers on the copies.
    panel = objects[0].data.materials[0]
    leaf = objects[2].data.materials[0]
    assert panel != leaf and panel.users == 2 and leaf.users == 6
    pigment = leaf.node_tree.nodes['Color'].outputs[0].default_value
    panel.node_tree.nodes['Color'].outputs[0].default_value = pigment[:]
    panel.diffuse_color = pigment[:]
    return record


if __name__ == '__main__':
    artwork()
