"""Lower wing return line visible at 14:16. No separate raised plate is assumed."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFilter
from surface_art import Sheet,BASE

FILE='V32-return.png'
SIZE=(2560,640)
BOUNDS=(-5.86,.54,2.56,.64)


def main(art):
    a=Sheet(BOUNDS,SIZE,321478,3)
    seam=[(-5.032,.807),(-4.955,.816),(-4.7,.844),(-4.343,.882),
          (-4.117,.907),(-3.875,.929),(-3.85,.928),(-3.842,.921),
          (-3.84,.908),(-3.84,.783)]
    # The shadow under the first portion grows as the aircraft rolls.
    # Restrict the printed part of that contrast to a slim dark return.
    a.poly(seam+[(-3.84,.676),(-5.032,.635)],(165,135,128))
    a.line(seam,.018,(150,138,120))
    a.line([(x-.003,y-.005)for x,y in seam],.004,(184,106,145))
    a.line(seam,.009,(77,158,76))
    a.line(seam,.004,(40,161,59))
    a.line(seam[:3],.012,(53,146,69))
    a.line(seam[:2],.017,(47,146,68))
    # Soft transverse colour change near the collar and a few interruptions.
    a.line([(-5.426,.58),(-5.417,.764)],.0035,(153,139,118))
    for x,y in [(-4.855,.827),(-4.626,.852),(-4.523,.863),(-4.081,.910),(-3.852,.925)]:
        a.ellipse(x,y-.014,.0034,.0036,(113,147,102))
        a.streak(x-.002,y-.014,-.034,.0026,5)
    a.line([(-4.327,.882),(-4.290,.887)],.004,(94,138,75))
    a.line([(-3.842,.912),(-3.841,.888)],.004,(124,135,114))
    target=Path(art)/FILE
    a.save(target,noise=(.91,.8,.4),rough=1.)
    mask=Image.new('L',SIZE)
    polygon=[(-5.76,.625),(-5.76,.768),(-5.03,.848),(-4.61,.892),
             (-3.870,.954),(-3.821,.952),(-3.823,.903),(-3.837,.883),
             (-3.837,.657)]
    path=[tuple(round(b/a.scale) for b in a.pt(x,y)) for x,y in polygon]
    ImageDraw.Draw(mask).polygon(path,fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(1.75))
    with Image.open(target) as paint:
        output=Image.composite(paint,Image.new('RGB',SIZE,BASE),mask)
    output.putalpha(mask)
    output.save(target,compress_level=6)


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else '.research/mk1-exterior/art')
