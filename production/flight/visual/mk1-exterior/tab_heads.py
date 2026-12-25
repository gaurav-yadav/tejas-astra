"""Offline V56 retouch of the two V10 quarter islands. Pass the art directory."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from surface_art import BASE, Sheet


SOURCE = '8b7697435a7d12f8c0ebb15f62834266557f1073b7fd17655551da6cc0446b10'
# Local V10 texels in thousandths of (-body X, projected d).
LEFT, TOP = 3995, -148
SIZE = (4260 - LEFT, 306 - TOP)


def restore(patch):
    """Feather clean nearby V10 paint over the old runs, keeping the lower seam."""
    def repair(x0, d0, x1, d1, dx, dy):
        mask = Image.new('L', SIZE)
        ImageDraw.Draw(mask).rectangle((x0-LEFT, d0-TOP, x1-LEFT, d1-TOP), 255)
        donor = patch.crop((dx, dy, dx+SIZE[0], dy+SIZE[1]))
        patch.paste(donor, (0, 0), mask.filter(ImageFilter.GaussianBlur(2)))

    # Clear the column first so later horizontal donors contain plain paint.
    repair(4098, -100, 4142, 231, -65, 0)
    repair(4118, -135, 4234, -110, 0, 47)
    repair(4086, 34, 4253, 94, 0, 81)
    repair(4103, 232, 4257, 262, 0, -46)
    repair(4107, 279, 4245, 303, 0, -113)


def paint(patch, port):
    restore(patch)
    sheet = Sheet((LEFT, TOP, *SIZE), SIZE, 5601 if port else 5602, scale=4)

    # The older underlying paint already has the long join visible in
    # 0102 and f02530. Keep its existing relief and paint only the marks.
    def head(x, d, r, bright=False):
        # Include the painted rim and downsampling fringe in the clearance.
        for low, high in ((-113, 14), (120, 259)):
            if x + r + 12 >= 4100 and low - r - 12 <= d <= high + r + 12:
                raise ValueError(f'Head too close to tab at {x}, {d}')
        if bright:
            sheet.ellipse(x, d, r+1, r+1, (112, 144, 93))
            sheet.ellipse(x, d, r, r, (232, 65, 169))
            sheet.ellipse(x+.6, d-.4, r*.61, r*.57, (247, 55, 177))
            sheet.line([(x-r*.52, d+.6), (x+r*.38, d-.4)], 1.1, (133, 118, 121))
        else:
            sheet.dot(x, d, r, 98, 'flush' if port else 'small')

    # Placement and wear are visual estimates. Keep the forward strip
    # independent of the short runs on the three fixed bridges.
    for i, (x, d) in enumerate([(4042,-94), (4039,-41), (4040,9),
                                (4043,60), (4047,114), (4051,173),
                                (4058,231), (4066,285)]):
        if i != (3 if port else 0):
            head(x, d, 4 if port else 5, i in ((2, 6) if port else (1, 2, 4, 5, 7)))

    if port:
        for x, d in [(4122,-134), (4210,-136), (4080,48), (4219,62),
                     (4237,94), (4076,151), (4082,220), (4124,283), (4232,278)]:
            head(x, d, 3.8)
        head(4080, 234, 4.2, True)
        head(4181, 276, 4, True)
        sheet.line([(4047,230), (4059,232), (4084,230)], 2, (181, 112, 128))
    else:
        # LA-5021, 0841. Broken bright rows with a few much duller centres.
        for x, d, bright in [(4094,-133,True), (4135,-134,False),
                             (4181,-135,True), (4228,-137,True),
                             (4090,39,True), (4131,37,False), (4177,36,False),
                             (4220,35,True), (4241,65,True), (4217,95,True),
                             (4140,100,False), (4094,101,True),
                             (4101,281,False), (4144,280,True),
                             (4187,279,True), (4232,278,False),
                             (4104,297,True), (4143,296,False),
                             (4189,294,True), (4234,292,True)]:
            head(x, d, sheet.r.uniform(4.2, 5.4), bright)
        sheet.line([(4046,72), (4087,69), (4140,68)], 4, (182, 110, 128))
        sheet.line([(4071,84), (4092,83), (4111,81)], 2, (152, 135, 128))
        sheet.line([(4058,273), (4080,271), (4113,270)], 2, (157, 139, 128))

    # Add the reflectance, roughness and height changes over the existing grain.
    ink = sheet.img.resize(SIZE, Image.Resampling.LANCZOS)
    rgb = np.asarray(patch, dtype=np.int16) + np.asarray(ink) - BASE
    return Image.fromarray(rgb.clip(0, 255).astype('uint8'))


def main(directory):
    source = directory / 'V10-quarters.png'
    if sha256(source.read_bytes()).hexdigest() != SOURCE:
        raise ValueError('Unexpected V10 quarter artwork')
    with Image.open(source) as original:
        result = original.copy()
    for offset in (305, 1329):
        box = (LEFT-1680, offset+TOP, 4260-1680, offset+306)
        result.paste(paint(result.crop(box), port=offset == 305), box)
    with (directory / 'V56-tabs.png').open('xb') as output:
        result.save(output, format='PNG', compress_level=7)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
