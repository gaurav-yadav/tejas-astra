"""V14 port nose lining. Generate with Python -B, then apply on a fresh offline copy.

Guide 07 (AW 00:30) shows two offset pairs behind the marked door.
Mk1 f01502 and f01134 leave the far surface too dark to confirm a repeat.
The relief sign, edge profile and placement are provisional paint choices.
"""
from pathlib import Path


FILE = 'V14-nose-lining.png'
BOUNDS = (2.5066984, .038, .3976528, .133)
SIZE = (768, 256)


def artwork():
    import numpy as np
    from PIL import Image
    from surface_art import BASE

    # Closed local X increases toward the nose, Y toward the upper edge
    # of the hanging plate. Keep a neutral field behind the visible half.
    x0, y0, width, height = BOUNDS
    w, h = SIZE
    x = x0 + (np.arange(w) + .5) * width / w
    y = y0 + (h - .5 - np.arange(h)[:, None]) * height / h
    pixels = np.full((h, w, 3), BASE, dtype=np.float32)

    def blend(mask, finish):
        pixels[:] += mask[..., None] * (finish - pixels)

    def fade(distance, span):
        t = np.clip(.5 - distance / span, 0., 1.)
        return t * t * (3. - 2. * t)

    # Three-sided painted return. Fade into the same lining aft without
    # drawing a transverse seam at the limit of the photographic evidence.
    front = fade(2.722 - x, .034)
    edge = np.minimum(2.90435 - x, np.minimum(y - .038, .171 - y))
    blend(front * fade(edge - .009, .006), (186, 122, 151))
    blend(front * fade(edge - .003, .004), (171, 127, 132))

    # Four soft round impressions. The rims share the lining pigment.
    for cx, cy, radius in ((2.734, .125, .0215), (2.803, .125, .021),
                           (2.771, .076, .021), (2.841, .076, .0205)):
        r = np.hypot(x - cx, y - cy) / radius
        blend(fade(r - 1.02, .35), (190, 119, 144))
        blend(fade(r - .89, .28), (117, 148, 106))
        blend(fade(r - .68, .42), (95, 149, 100))

    # A short oblique light stroke with a darker core at the upper end.
    def stroke(ax, ay, bx, by, radius, finish):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax)*dx + (y - ay)*dy) / (dx*dx + dy*dy), 0., 1.)
        distance = np.hypot(x - ax - t*dx, y - ay - t*dy)
        blend(fade(distance - radius, .003), finish)

    stroke(2.848, .167, 2.870, .117, .007, (186, 123, 151))
    stroke(2.848, .166, 2.857, .146, .003, (84, 144, 125))
    path = Path(__file__).resolve().parents[4] / '.research/mk1-exterior/art' / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.rint(pixels).astype('uint8')).save(path, compress_level=7)
    print(FILE, SIZE, path.stat().st_size, 'bytes')


def project(ob):
    x0, y0, width, height = BOUNDS

    def mapping(face, points):
        return [((p.x - x0) / width, (p.y - y0) / height) for p in points]

    return mapping


def apply():
    import bpy
    import coating

    assert bpy.app.background
    ob = bpy.context.scene.objects['SM_TJ_FrontDoorInset_L']
    mesh = ob.data
    # Both broad slots share the source. In the folded local layout
    # the +Z surface faces the well and becomes the visible inside at f1.
    assert mesh.users == 1 and ob.material_slots[1].link == 'DATA'
    assert mesh.materials[0] == mesh.materials[1] == bpy.data.materials['M_TJ_Lining']
    inside = [p for p in mesh.polygons if p.material_index == 1]
    assert len(inside) == 308 and all(p.normal.z > .95 for p in inside)
    assert 'UV_V14Lining' not in mesh.uv_layers
    image = coating.texture('TJ • V14 • Nose lining', FILE)
    return coating.seat_rows([ob], 'V14Lining', image, project,
                             predicate=lambda obj, index: index == 1,
                             contrast=.93, rough=.48, relief=.0022, strength=.32)


if __name__ == '__main__':
    artwork()
