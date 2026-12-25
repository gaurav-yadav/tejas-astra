"""V63 · short interruptions along the lower curve of the numbered face.

The V21 file already has thin land along the rim. The V61 bend puts
the innermost dark rectangle right beside a visible side wall. Raise its
value, shorten the other two accents and stagger the little highlights.
Use the V21 finish as input. Preserve the scuff mask in alpha.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from door_satin import RECT,SIZE,FILE


def paint(art):
    with Image.open(art/FILE) as im:
        assert im.size==SIZE and im.mode=='RGBA'
        p=np.asarray(im).copy()
    w,h=SIZE
    x=RECT[0]+(np.arange(100)[None,:]+.5)*RECT[2]/w
    y=RECT[1]+(np.arange(h)[:,None]+.5)*RECT[3]/h
    rgb=p[:,:100,:3].astype(float)
    def edge(a):
        t=np.clip(a,0.,1.)
        return t*t*(3.-2.*t)
    def brush(mask,tone):
        f=mask[:,:,None]
        rgb[:]+=f*(tone-rgb)
    for sd,off in enumerate((0.,.70)):
        # Replace the long bars with paint from the local margin.
        for v,r,width in [(.308,.022,.012),(.424,.016,.008),(.564,.04,.007)]:
            mask=edge((r+.0055-abs(y-v-off))/.0033)
            band=edge((x-.0042)/.0028)*edge((.0146+width-x)/.0027)
            brush(mask*band,np.roll(rgb,-24,axis=1))
        # Layer fine soft returns just inside the roll, retaining a
        # visible land between the paint and the actual side wall.
        for i,(v,vary,half,radius) in enumerate(((.344,.0016,.009,.0033),
                                                 (.424,-.0009,.013,.0039),
                                                 (.554,.0019,.025,.0036))):
            t=(y-v-off+vary*sd)/half
            c=.0109+(.002 if i==0 else 0.)+.0011*np.sin(2.*t+sd)+.0013*t*t
            gate=edge((1.14-abs(t))/.27)
            rim=edge(1.3-abs(x-c)/radius)
            ink=gate*rim
            brush(ink,((123,140,96) if i==0 else (68,146,74)))
            brush(np.exp(-((x-c-.0041)/.00155)**2)*gate*.63,(193,95,140))
            if i:
                spot=np.exp(-((x-c)/.0023)**2-((t-.28+.21*sd)/.19)**2)
                brush(spot,(168,95,136))
        # Prevent the new accent from reading as a second thin tip.
        # Follow the genuine bevel and let its width show through.
        brush(np.exp(-((y-off-.308)/.021)**2-((x-.008)/.0021)**2)*.38,
              (181,122,134))
    p[:,:100,:3]=np.uint8(np.clip(np.rint(rgb),0,255))
    Image.fromarray(p).save(art/'V63-rim.png',compress_level=7)


if __name__=='__main__':paint(Path(sys.argv[1]))
