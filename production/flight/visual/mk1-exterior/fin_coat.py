"""V11 fin sides. Original finish over the V7 paint and UV_Fin lettering.

LA-5021 0841 and V01 show interrupted pale points below the cap. 0856
shows polish at the lower rear edge. LA-5022 0100, f03335 and A support
small bright heads beside the break. Positions and sheen are art estimates.
"""
from pathlib import Path


FILE = 'V11-fin.png'
START = 2.40
LOW = 2.48
SPAN = 4.56
SIZE = 2048


def paint(sheet, port):
    """Draw aft and up, using the same closed-pose coordinates as the UVs."""
    from PIL import ImageDraw, ImageFilter

    rng = sheet.r
    # A slightly chalkier leading strip. Stop before the existing light,
    # badges and lettering. The broad V7 diagonal is already in the paint.
    sheet.poly([(3.49, 2.91), (3.92, 2.94), (4.44, 3.37),
                (4.24, 3.44), (3.86, 3.18)], (171, 141, 128))
    sheet.poly([(4.57, 3.78), (4.82, 3.80), (5.48, 4.34),
                (5.25, 4.35)], (166, 119, 128))
    sheet.poly([(5.26, 2.91), (5.46, 2.91), (5.62, 3.60),
                (5.81, 4.32), (5.66, 4.32), (5.29, 3.14)], (170, 135, 128))

    # A soft change of sheen across the rear face and a rubbed lower band.
    sheet.poly([(5.54, 2.88), (6.115, 2.88), (6.407, 4.316),
                (5.89, 4.316), (5.65, 3.35)], (166, 134, 128))
    sheet.poly([(5.57, 2.88), (6.106, 2.88), (6.112, 2.976),
                (5.94, 2.949), (5.69, 2.97)], (171, 116, 128))
    sheet.img = sheet.img.filter(ImageFilter.GaussianBlur(sheet.p * .015))
    sheet.ink = ImageDraw.Draw(sheet.img)

    # Short catches beside existing seams. Leave the centre of the face quiet.
    for x, z, length, rise in (
        (3.87, 3.132, .206, .165), (4.09, 3.307, .062, .050),
        (4.74, 3.836, .143, .113), (5.12, 4.139, .174, .137),
        (5.23, 4.361, .126, .003), (5.54, 4.358, .105, .002),
        (6.13, 4.357, .189, .004), (5.69, 2.887, .218, .003),
    ):
        z += rng.uniform(-.002, .002)
        sheet.line([(x, z), (x + length, z + rise)], .0032, (182, 105, 131))

    # 0841: the brightest interrupted run is on the right. Small clusters,
    # with the occasional pale centre. The old plate carries the base row.
    # Leave the pre-existing row below the forward fairing legible on
    # its own. Extra flecks there read twice at shallow angles.
    groups = ((6.06, 6.11),) if port else ((5.91, 5.96), (6.07, 6.24))
    for first, last in groups:
        x = first
        while x < last:
            z = 4.378 + (x - 5.3) * .013 + rng.uniform(-.004, .004)
            sheet.dot(x, z, rng.uniform(.004, .006), kind='dome')
            if rng.random() < .35:
                sheet.ellipse(x, z, .003, .003, (202, 82, 142))
            x += rng.uniform(.03, .046)

    # Short fragments parallel to the diagonal, clear of the light surround.
    for x in (3.96, 4.00, 4.075, 4.118, 4.152, 4.69, 4.738, 4.77, 4.872):
        if rng.random() < .24:
            continue
        z = 3.20 + .795 * (x - 3.96) + rng.uniform(-.004, .004)
        sheet.dot(x, z, .0043, kind='dome')

    # Thin seam turning under the forward cap, strongest on the right.
    path = [(5.613, 4.475), (5.6, 4.399), (5.583, 4.375),
            (5.556, 4.371), (5.30, 4.371)]
    sheet.trace(path, w=.0028, ink=108 if port else 84, depth=90, lip=176)
    # The narrow darker ticks are paint interruptions, with no baked shadow.
    for x, z in ((5.778, 4.175), (5.575, 3.371)):
        edge = 5.813 if z > 4 else 5.605
        sheet.line([(edge, z - .015), (edge + .005, z + .006)],
                   .007, (91, 147, 109))
        if z > 4:
            sheet.dot(x, z, .013, kind='head')
        sheet.ellipse(x, z, .008, .008, (226, 62, 166))
        sheet.dot(edge - .012, z + .001, .0037, 98, 'small')

    # 0856 glints are strongest near the aft end. V06 already has the
    # surrounding line and lower return. Break the sheen just inside it.
    for x in ((5.78, 6.01, 6.049) if port else (5.66, 5.69, 5.83, 5.98, 6.01, 6.065)):
        z = 2.891 + rng.uniform(-.003, .003)
        sheet.dot(x, z, rng.uniform(.004, .006), kind='dome')
    if not port:
        sheet.line([(5.958, 2.895), (6.031, 2.894)], .003, (194, 88, 131))
        sheet.line([(6.288, 4.414), (6.288, 4.482)], .003, (181, 113, 130))
        for z in (4.431, 4.452, 4.478):
            sheet.dot(6.288, z, .005, kind='dome')


def artwork():
    from PIL import Image
    from surface_art import BASE, Sheet

    path = Path(__file__).resolve().parents[4] / '.research/mk1-exterior/art' / FILE
    atlas = Image.new('RGB', (SIZE, SIZE), BASE)
    half = SIZE // 2
    for row in (0, 1):
        sheet = Sheet((START, LOW, SPAN, SPAN / 2), (SIZE, half), 110841 + row, scale=3)
        paint(sheet, port=row == 0)
        side = sheet.img.resize(sheet.size, Image.Resampling.LANCZOS)
        atlas.paste(side.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (0, row * half))
    path.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(path, compress_level=7)


def retire_flat_marks(mat):
    # Suppress just the old rectangular dash and white dot beside the
    # seam. Use the two mirrored islands in the r20/print_fin layout,
    # without modifying its packed artwork or the serial number.
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    old=next(n for n in nodes if n.type=='TEX_IMAGE' and n.image.name=='TJ • V20 • Fin')
    uv=old.inputs[0].links[0].from_socket
    alpha=old.outputs['Alpha']
    out,=[line.to_socket for line in alpha.links]
    assert uv.node.uv_map=='UV_Fin' and out.node.type=='MIX_RGB'
    top=min(n.location.y for n in nodes)-391
    def calc(category,op,label,x,y):
        n=nodes.new('ShaderNode'+category)
        n.name=n.label='V11 · '+label
        n.location=(x,top+y)
        n.operation=op
        return n
    for i,(x,z) in enumerate(((-5.494,3.29),(-5.608,3.482))):
        u=(x+6.6)/4
        v=(z-2.465)/4
        for j,location in enumerate(((u,.5+v,0.),(1-u,v,0.))):
            k=2*i+j
            y=-259*k
            d=calc('VectorMath','DISTANCE','Prior mark '+str(k),-1470,y)
            link(uv,d.inputs[0])
            d.inputs[1].default_value=location
            keep=calc('Math','GREATER_THAN','Outside '+str(k),-1210,y)
            link(d.outputs['Value'],keep.inputs[0])
            keep.inputs[1].default_value=.0059
            cut=calc('Math','MULTIPLY','Keep ink '+str(k),-951+217*k,y)
            link(alpha,cut.inputs[0])
            link(keep.outputs[0],cut.inputs[1])
            alpha=cut.outputs[0]
    link(alpha,out)


def apply():
    import bpy
    import coating

    scene = bpy.context.scene
    assert bpy.app.background and scene.frame_current == 1
    root = scene.objects['TJ • Root']
    fixed = scene.objects['SM_TJ_Fin']
    rear = scene.objects['SM_TJ_FinRear']
    assert fixed.parent == root and rear.parent.name == 'CTRL_TJ_FinRear'
    for ob, material in ((fixed, 'M_TJ_FinPaint'), (rear, 'M_TJ_Rudder')):
        assert ob.data.users == 1 and 'UV_Fin' in ob.data.uv_layers
        assert [m.name for m in ob.data.materials] == [material, material]

    def project(ob):
        # Bind once in root space. FinRear has a rotated local frame.
        transform = root.matrix_world.inverted() @ ob.matrix_world

        def mapping(face, points):
            coords = [transform @ p for p in points]
            if min(p.y for p in coords) < 0 < max(p.y for p in coords):
                return [(.01, .01)] * len(points)
            bottom = .5 if sum(p.y for p in coords) > 0 else 0
            return [((-p.x - START) / SPAN, bottom + (p.z - LOW) / SPAN) for p in coords]
        return mapping

    image = coating.texture('TJ • V11 • Fin coat', FILE)
    record = coating.seat_rows([fixed, rear], 'V11Fin', image, project,
                             predicate=lambda ob, i: i in (0, 1),
                             contrast=.84, rough=.55, relief=.0022, strength=.30)
    retire_flat_marks(fixed.data.materials[0])
    return record


if __name__ == '__main__':
    artwork()
