"""V38 · two lower access panels in f20530, f20533, f20535 and f17478.

The square and dull strokes next to the ochre glint, small breaks along the
rear edges and irregular border catch are visible. Smaller grains, the number
and pitch of fasteners and the inset height are estimates on the game asset.
"""
from pathlib import Path
from PIL import Image
import numpy as np
from surface_art import Sheet, BASE

A=Path(__file__).resolve().parents[4]/'.research'/'mk1-exterior'/'art'
FILE='V38-panels.png'
WINDOW=(-3.071,-.53,.59,.78)


def plate():
    s=Sheet(WINDOW,(826,1092),173841)
    s.poly([(-3.052,-.466),(-2.534,-.5),(-2.494,-.414),(-2.845,-.351),
            (-2.958,-.394),(-2.986,-.344),(-3.052,-.376)],(156,149,129))
    s.poly([(-2.711,-.139),(-2.554,-.136),(-2.541,-.448),(-2.624,-.477),
            (-2.602,-.316),(-2.611,-.266)],(173,114,128))
    s.poly([(-3.027,-.047),(-2.632,-.047),(-2.59,.142),(-2.847,.063),(-3.036,.05)],(162,137,128))
    s.box(-2.61,.079,.061,.239,(171,116,129),.006)
    for x,y,w,h in [(-2.606,-.269,.027,.141),(-2.606,-.416,.043,.041)]:
        s.box(x,y,w+.006,h+.004,(151,145,115),.002)
        s.box(x-.001,y,w,h,(128,147,116),.002)
    for i in range(11):
        y=-.326+.0108*i
        x=-2.644+s.r.uniform(-.004,.002)
        s.line([(x,y),(x+s.r.uniform(.022,.035),y+.001)],.0026,
                 (106+i%3*21,152,125))
    for y0,y1 in ((-.456,-.151),(-.032,.183)):
        x=-2.566
        s.trace([(x,y0),(x-.002,y1)],.0025,125,106,180)
        for y in (y0+.019,y1-.024):
            s.dot(x-.013,y,.0041,99,'flush',s.r.random()*2)
    for y in (-.143,.192):
        for x in (-2.959,-2.780):
            s.streak(x,y,-.054,.0073,18,-.0015)
            s.ellipse(x,y,.011,.006,(119,156,107))
        s.line([(-3.015,y-.001),(-2.917,y-.001)],.0017,(191,86,140))
    for y in (-.286,.076):
        s.line([(-2.968,y-.052),(-2.970,y+.052)],.0046,(94,154,89))
        s.line([(-2.975,y-.044),(-2.977,y+.047)],.0027,(192,117,139))
        s.streak(-2.728,y,-.229,.068,19,.007)
        for i in range(26):
            x=-2.701+s.r.uniform(-.31,.136)
            a=y+s.r.uniform(-.089,.085)
            s.streak(x,a,-s.r.uniform(.021,.108),s.r.uniform(.001,.006),
                     s.r.uniform(-8,13),s.r.uniform(-.004,.005))
    s.streak(-2.64,-.322,-.073,.016,22,-.0017)
    s.line([(-2.68,-.307),(-2.657,-.302)],.002,(209,97,139))
    s.save(A/FILE,(5.4,3.5,1.5),1.33)


def offsets():
    # The V12 image is still shared with the four tips. Store only the signed
    # increment in the additional map. 128 encodes zero for all channels.
    old,new=(np.asarray(Image.open(A/name)).astype('i2') for name in ('V12-web.png','V38-field.png'))
    d=new-old
    assert d.shape==(1128,2640,3)
    assert not d[:276].any() and not d[852:].any()
    assert not d[:,:132].any() and not d[:,2076:].any()
    assert d.min()>-128 and d.max()<128
    aux=A/'V38-satin.png'
    Image.fromarray((d+128).astype('u1')).save(aux,compress_level=8)
    assert np.array_equal(old+np.asarray(Image.open(aux)).astype('i2')-128,new)
    print('Local satin changes',int(np.any(d,2).sum()),aux.stat().st_size)


if __name__=='__main__':
    plate()
    offsets()
