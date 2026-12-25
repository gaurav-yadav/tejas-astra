"""V64 · retouch the V38 signed finish under the four inset strokes.

Leave the hooded centre heads, double rectangle, door finishes and the
surrounding atlas in place. The stops are visual estimates in skin UVs.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from ventral_field_art import Field


def main(folder):
    with Image.open(folder/'V38-satin.png') as im:
        rgb=np.array(im)
        assert im.size==(2640,1128) and im.mode=='RGB'
    f=Field()
    # V38 used darker soft fields to give the flat decals a seat. Bring
    # back the narrow areas of clean metal between the new rolled lips.
    for x in (-1.439,-1.3576,-1.2762,-1.1954):
        f.touch(x,.001,.032,.152,(22,-12,4),power=6)
    for x,y,length,shift in (
        (-1.451,-.054,.048,.0007), (-1.345,.103,.022,-.0008),
        (-1.288,.051,.025,-.0003), (-1.208,-.112,.018,.0008),
        (-1.183,.004,.075,-.0005), (-1.370,-.029,.019,.0004),
    ):
        f.edge((x,y),(x+shift,y+length),.0039,(82,-48,17),.51)
    # Glints just outside the slot row persist intermittently through the roll.
    for x,y in [(-1.659,.079),(-1.687,.115),(-1.711,.055),(-1.661,.029),
                (-1.697,.089),(-1.737,.134),(-1.626,.039),
                (-.947,-.107),(-.946,-.114),(-.939,-.109)]:
        f.touch(x,y,.008,.005,(91,-55,11),power=4)
        f.edge((x-.008,y-.005),(x-.002,y-.003),.003,(51,-26,6))
    # RGB values in this texture are signed differences from V12, biased by 128.
    # Keep neutral grey exactly neutral outside the altered region.
    work=f.finish(rgb)
    work.save(folder/'V64-web.png',compress_level=7)


if __name__=='__main__':main(Path(sys.argv[1]))
