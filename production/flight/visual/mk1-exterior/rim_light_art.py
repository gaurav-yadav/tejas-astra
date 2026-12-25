"""V39 · original surface response for the top of the fixed wing return.

The panel split and interrupted glints are visible on the bank in 0770,
0771 and f18498. Fine spacing follows our existing V8 printed patches.
The edge and coordinates below belong to the game mesh only.
"""
from pathlib import Path
import numpy as np
from PIL import Image

ART=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
FILE='V39-lip.png'
# Left and right upper UV islands share this strip in UV_V7_Registration.
ORIGIN=(-4.064,.900)
SPAN=(.125,3.20)
ROWS=[(.946,-4.027807),(1.024,-4.024789),(1.102,-4.02204),(1.18,-4.01958),
      (1.272,-4.01684),(1.364,-4.01422),(1.456,-4.01195),(1.548,-4.01028),
      (1.640,-4.00944),(1.852,-4.00918),(2.064,-4.00979),(2.276,-4.01098),
      (2.488,-4.01245),(2.5236,-4.01269),(2.700,-4.0139),(2.956,-4.01653),
      (3.212,-4.02023),(3.468,-4.02367),(3.724,-4.02809),(3.980,-4.00849),
      (4.004,-4.00665),(4.028,-4.00482),(4.052,-3.98798)]


def fade(x):
    v=np.clip(x,0.,1.)
    return v*v*(3.-2.*v)


def data():
    width,height=160,4096
    x=ORIGIN[0]+(np.arange(width)+.5)*(SPAN[0]/width)
    y=ORIGIN[1]+(height-.5-np.arange(height))*(SPAN[1]/height)
    row,edge=np.array(ROWS).T
    u=(x[None,:]-np.interp(y,row,edge)[:,None])
    y=y[:,None]
    # Small tilt in the normal across the lip shifts the highlight with
    # the sun. R controls tone, G the polish and B the shallow transverse fold.
    rnd=np.random.default_rng(3918498)
    s=.38*np.sin(47*y)+.24*np.cos(113*y)+.28*np.sin(16*y)
    noise=rnd.standard_normal(u.shape)
    width=.0163+.0022*s
    q=(u-.0158)/width
    along=fade((y-.986)/.048)*fade((3.978-y)/.091)
    along*=1-.64*fade((y-3.733)/.236)
    for at in (1.068,2.108,2.213,3.214,3.764):
        along*=fade((abs(y-at)-.012)/.005)
    for at in (1.679,2.677):
        for d in (-.021,.021):
            along*=fade((abs(y-at-d)-.014)/.006)
    band=fade((.53-abs(q))/.098)*along
    red=128+band*(15.+4*s+noise*1.7)
    green=128+band*(-71.+12*s+noise*1.6)
    blue=128+fade((.578-abs(q))/.124)*along*(-166*q+noise*.56)
    def tone(mask,r,g,b):
        for a,val in zip((red,green,blue),(r,g,b)):
            a+=mask*(val-a)
    # V8 already has two paired dark breaks and five short marks on the
    # moving side. Continue the dark intervals onto this side of the seam.
    for at in (1.679,2.677):
        for d in (-.021,.021):
            dist=abs(y-at-d)
            tone(fade((.016-dist)/.004)*fade((.025-u)/.004),40,146,76)
            tone(fade((.012-dist)/.004)*fade((.013-u)/.003),63,112,100)
            tone(fade((.012-dist)/.005)*fade((.0032-abs(u-.026))/.002),165,87,166)
    for at in (1.068,2.108,2.213,3.214,3.764):
        dist=abs(y-at)
        tone(fade((.015-dist)/.004)*fade((.021-u)/.005),66,131,107)
        dist=np.hypot((u-.028)*1.04,y-at)
        tone(fade((.010-dist)/.002),65,84,89)
        tone(fade((.0084-dist)/.002),244,75,154)
        tone(fade((.0046-dist)/.002),214,64,166)
    rgb=np.clip(np.rint(np.stack([red,green,blue],2)),0,255).astype('uint8')
    assert np.all(rgb[:12]==128) and np.all(rgb[-12:]==128)
    return Image.fromarray(rgb)


if __name__=='__main__':
    data().save(ART/FILE,compress_level=8)
