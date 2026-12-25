"""V55 FinBase finish around the two existing V1_HousingInk arcs.

Mk1 0100 and 0104 show a darker round field, two points above it,
two per side and four below. 0841 supports the grouping on the right.
Register follows V1 marks.py. Point sizes, wear and sheen are estimates.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

import base_paint


FILE = 'V55-fairing.png'
SCALE = 6


def cluster(patch, port):
    """Offsets in V10 texels from aft 5.802, z 2.588, positive down."""
    size = patch.width * SCALE
    work = patch.resize((size, size), Image.Resampling.NEAREST)
    pen = ImageDraw.Draw(work)

    def point(x, y):
        return round(size / 2 + x * SCALE), round(size / 2 + y * SCALE)

    def oval(x, y, rx, ry, finish):
        pen.ellipse((*point(x - rx, y - ry), *point(x + rx, y + ry)), finish)

    def rub(points, width, finish):
        pen.line([point(x, y) for x, y in points], finish, round(width * SCALE))

    # Pigment, roughness and relief. Let scene lighting pick up the rim.
    # The only ochre comes from the original separate V1 stroke.
    oval(0, 0, 20, 22, (148, 137, 121))
    oval(0, 0, 18.8, 20.7, (86, 136, 87))
    oval(0, 0, 17.6, 19.4, (111, 106, 154))
    oval(0, 0, 15.5, 17.8, (99, 122, 163))
    if port:
        rub([(-18, -13), (-15, -17), (-11, -19)], 2.5, (189, 73, 161))
        rub([(-13, -15), (-10, -17)], 1.1, (161, 89, 153))
        rub([(10, 16), (14, 12), (15, 10)], 1.3, (136, 117, 147))
    else:
        rub([(13, -15), (10, -17), (6, -18)], 2, (161, 92, 158))
        rub([(-19, 5), (-18, 8)], 1.6, (123, 118, 142))

    # Thin shaded rings around the ten new low heads. The reference
    # shows two above, two on each side and four at the bottom.
    for x, y, radius in (
        (-12.6, -36, 5.2), (12.6, -36, 5.5),
        (-38, -11, 5.7), (38, -11, 5.4),
        (-38, 12, 5.4), (38, 12, 5.5),
        (-38, 33, 5.3), (-12.6, 33, 5.8), (12.6, 33, 5.3), (38, 33, 5.6),
    ):
        oval(x, y, radius, radius * .92, (82, 145, 73))
        oval(x, y, radius - 1, radius * .92 - 1, (116, 99, 155))
        oval(x, y, radius - 2, radius * .92 - 2, (94, 121, 177))

    return work.resize(patch.size, Image.Resampling.BOX)



def ridge(result):
    """A short run below the port bulge. Keep all specular glints live."""
    from math import sin, pi
    from PIL import ImageFilter
    x0=round((4.294-base_paint.START)*1000)
    x1=round((6.302-base_paint.START)*1000)
    hi,lo=46,263
    work=result.crop((x0,hi,x1,lo))
    # Green modulates roughness. Avoid painting a highlight onto grey.
    mask=Image.new('L',work.size)
    pen=ImageDraw.Draw(mask)
    for i in range(1,1408):
        t=i/1408
        x=i+76
        z=2.712+.016*t-.022*sin(pi*t)
        y=round(1000*(base_paint.TOP-z))-hi-6
        w=round(5+23*sin(pi*t))
        pen.line((x,y-w,x,y+w),fill=round(193*sin(pi*t)**.61))
    mask=mask.filter(ImageFilter.GaussianBlur(10))
    r,g,b=work.split()
    work=Image.merge('RGB',(r,Image.composite(g.point(lambda v:max(0,v-88)),g,mask),b))
    result.paste(work,(x0,hi))
    # The fine run meets the rear casing above the U. The exact
    # termination disappears into the low-contrast paint.
    paper=Image.new('RGBA',(work.width*3,work.height*3))
    pen=ImageDraw.Draw(paper)
    def point(x,z):
        return round(3000*(x-4.294)),round((1000*(base_paint.TOP-z)-hi)*3)
    line=[(4.813,2.587),(4.987,2.59),(5.224,2.597),(5.428,2.609),
          (5.641,2.635),(5.696,2.639),(5.786,2.643),(6.048,2.657),(6.277,2.667)]
    for dz,paint,width in [(-.0018,(172,124,141,185),11),
                           (0.,(85,149,88,233),8),(.0014,(154,129,128,172),4)]:
        pen.line([point(x,z+dz)for x,z in line],paint,width,joint='curve')
    for x,z in ((4.408,2.735),(4.407,2.702),(4.406,2.673),
                (4.445,2.727),(4.446,2.702),(4.446,2.667),(5.705,2.663)):
        i,j=point(x,z)
        for radius,paint in [(15,(86,140,96,204)),(9,(157,106,151,232))]:
            pen.ellipse((i-radius,j-radius,i+radius,j+radius),paint)
    # Three faint interruptions beside the port mark in 0100/0104.
    # Their hue and meaning are unclear. Keep the worn tonal footprint.
    for x,z,dx,dz in ((5.689,2.619,.001,.008),(5.688,2.607,.007,.002),
                      (5.687,2.596,.001,.007)):
        pen.line([point(x-.5*dx,z-.5*dz),point(x+.5*dx,z+.5*dz)],(84,147,123,178),12)
    paper=paper.resize(work.size,Image.Resampling.LANCZOS)
    result.paste(paper.convert('RGB'),(x0,hi),paper.getchannel('A'))

def artwork(folder):
    folder = Path(folder)
    with Image.open(folder / base_paint.FILE) as source:
        if source.mode != 'RGB' or source.size != (3584, 768):
            raise ValueError('Expected the V10 RGB fin base sheet at 3584 x 768')
        result = source.copy()
        x = round((5.802 - base_paint.START) * 1000)
        for offset in (0, base_paint.HEIGHT):
            y = round((base_paint.TOP - 2.588 + offset) * 1000)
            box = (x - 48, y - 48, x + 48, y + 48)
            result.paste(cluster(source.crop(box), offset == 0), box)
    ridge(result)
    result.save(folder / FILE, compress_level=7)


if __name__ == '__main__':
    artwork(Path(sys.argv[1]))
