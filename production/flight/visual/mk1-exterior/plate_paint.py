"""V10 brake skins. Generate offline from the V9 saved surfaces, then apply once.

AW fZs1dI_lHNo 0100/0104 and detail f02530 show isolated pale flecks
and a faint rub behind the port tabs. 0841 and f20180 place the brightest
starboard rows on the surrounding skin. Keep those off the moving plate.
The short marks, broken polish and differences between sides are art estimates.
"""
import json
from math import atan2, hypot
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4] / '.research/mk1-exterior'
FILE = 'V10-plate.png'
WIDTH, HEIGHT = .96, 1.20
SIZE = (1200, 1500)


def position(side, point):
    # Local Y runs aft. Local X reverses on the opposite panel.
    x, y, _ = point
    if side == 'L':
        return y + .06, .32 + x
    return y + .06, .92 - x


def rims(panel, side):
    # V5 alternates the original cut outline with eased corner vertices.
    # Only take points on the skin boundary shared with the cut lip.
    def indices(slot):
        return {i for face, index in zip(panel['faces'], panel['slots']) if index == slot
                for i in face}

    boundary = indices(0) & indices(5)
    assert len(boundary) == 176
    for hole in range(8):
        start = 120 + hole * 36
        eased = 432 + hole * 30
        loop = [position(side, panel['v'][i]) for i in
                (*range(start, start + 12), *range(eased, eased + 10))]
        assert all(i in boundary for i in range(start, start + 12))
        assert all(i in boundary for i in range(eased, eased + 10))
        cx = sum(x for x, y in loop) / len(loop)
        cy = sum(y for x, y in loop) / len(loop)
        yield sorted(loop, key=lambda p: atan2(p[1] - cy, p[0] - cx))


def burnish(sheet, loop, start, count, tone):
    # Broken arcs extend slightly under the existing bevel for filtering.
    cx, cy = (sum(q)/len(loop) for q in zip(*loop))
    arc = []
    for i in range(count):
        x,y=loop[(start + i) % len(loop)]
        d=.00156/hypot(x-cx,y-cy)
        arc.append((x+(x-cx)*d, y+(y-cy)*d))
    sheet.line(arc, .0055, (184, 95, 135))
    sheet.line(arc[1:-1], .0030, (tone+36, 60, 153))
    sheet.streak(arc[1][0],arc[1][1],.041,.005,13,.003)


def skin(sheet, panel, side):
    port = side == 'L'
    centre = .32 if port else .92
    # Slow variation follows the direction visible across the paint.
    # Vary both sides independently and retain the plate as a broad field.
    for i in range(31):
        x=sheet.r.uniform(.17,.80)
        y=centre+sheet.r.uniform(-.207,.185)
        sheet.streak(x,y,sheet.r.uniform(.04,.27),sheet.r.uniform(.003,.039),
                     sheet.r.uniform(-9,13),sheet.r.uniform(-.02,.021))
    for i, loop in enumerate(rims(panel, side)):
        # More rub at the middle pair. Leave the existing inner glints alone.
        start = (12, 2, 15, 6, 17, 5, 10, 0)[i] if port else (3, 14, 7, 18, 4, 16, 0, 11)[i]
        burnish(sheet, loop, start, 8 if i in (2, 5, 6) else 6, 181 + i % 3 * 4)
        if i in ((1, 5, 7) if port else (0, 2, 6)):
            burnish(sheet, loop, start + 11, 5, 180)

    # Short, discontinuous marks at the tab roots. No interior seam inferred.
    if port:
        marks = [(.119, -.104), (.118, -.034), (.119, .040), (.120, .150), (.136, .215)]
        rubs = [(.148, -.127, .018), (.157, -.050, .035), (.162, .046, .021),
                (.166, .078, .087), (.171, .175, .038)]
    else:
        marks = [(.120, -.110), (.120, .032), (.118, .091), (.117, .148),
                 (.118, .188), (.121, .213)]
        rubs = [(.125, -.048, .034), (.151, .073, .038), (.136, .164, .054)]
    for i, (aft, across) in enumerate(marks):
        x, y = aft + .06, centre + across
        sheet.dot(x, y, .0042, dark=78, kind='small')
        if i in (1, 4):
            sheet.line([(x-.004, y), (x-.002, y+.002), (x+.001, y+.003)],
                       .0017, (207, 83, 131))
    for aft, across, length in rubs:
        x, y = aft + .06, centre + across
        sheet.line([(x, y), (x+.001, y+length*.42), (x+.0013, y+length)],
                   .005, (181, 100, 128))
        sheet.line([(x, y), (x+.001, y+length*.42)], .0014, (179, 98, 128))

    # Narrow edge nicks, including the recurrent pale port fleck in 0100/0103.
    if port:
        sheet.line([(.790, .492), (.7905, .487), (.792, .485)], .003, (209, 88, 128))
        sheet.line([(.175, .547), (.178, .544), (.183, .545)], .002, (201, 91, 128))
    else:
        sheet.line([(.172, 1.147), (.175, 1.144), (.180, 1.145)], .0025, (198, 86, 128))


def snapshot():
    """Read the moving skins directly from the V9 Blender save, including local coordinates."""
    import bpy
    data = {}
    for side in 'LR':
        name = 'SM_TJ_AirBrake_' + side
        mesh = bpy.context.scene.objects[name].data
        data[name] = {'v': [list(p.co) for p in mesh.vertices],
                      'slots': [p.material_index for p in mesh.polygons],
                      'faces': [list(p.vertices) for p in mesh.polygons]}
    target = ROOT / 'art' / 'V10-plate-source.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, separators=(',', ':')))


def artwork():
    from PIL import Image, ImageFilter
    from surface_art import Sheet

    objects = json.loads((ROOT / 'art/V10-plate-source.json').read_bytes())
    sheet = Sheet((0, 0, WIDTH, HEIGHT), SIZE, 100841)
    for side in 'LR':
        skin(sheet, objects['SM_TJ_AirBrake_' + side], side)
    # The projection is restricted to the outer skin faces.
    sheet.save(ROOT / 'art' / FILE,noise=(2.76,1.94,.91),rough=1.6)
    result = Image.open(ROOT / 'art' / FILE)
    pigment, sheen, height = result.split()
    result.close()
    sheen = sheen.filter(ImageFilter.GaussianBlur(.64))
    Image.merge('RGB', (pigment, sheen, height)).save(ROOT / 'art' / FILE, compress_level=7)


def apply():
    import bpy
    import coating

    parts = [bpy.context.scene.objects['SM_TJ_AirBrake_' + side] for side in 'LR']
    for part in parts:
        assert part.data.users == 1 and len(part.data.vertices) == 684
        assert part.data.materials[0].name == 'M_TJ_Airframe'
        assert sum(face.material_index == 0 for face in part.data.polygons) == 109
        assert 'UV_V10Plate' not in part.data.uv_layers

    def project(part):
        side = part.name[-1]

        def mapping(face, points):
            if face.material_index != 0:
                return [(.01, .5)] * len(points)
            return [(u / WIDTH, 1 - v / HEIGHT) for u, v in
                    (position(side, point) for point in points)]
        return mapping

    image = coating.texture('TJ • V10 • Brake skins', FILE)
    return coating.seat_rows(parts, 'V10Plate', image, project,
                             predicate=lambda ob, i: i == 0,
                             contrast=.973, rough=.67, relief=.00284, strength=.405)


if __name__ == '__main__':
    import sys
    snapshot() if 'bpy' in sys.modules else artwork()
