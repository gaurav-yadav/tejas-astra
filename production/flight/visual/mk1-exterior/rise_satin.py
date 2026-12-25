"""V69. Uneven satin on the two sides of the rise, in the V29 strip.

Use the V55 sheet with both groups of heads intact. Alter the material
response over the rolled panels. No photograph is sampled and no large
light patch is drawn into the paint.
"""
from pathlib import Path
import numpy as np
import sys
from PIL import Image
from spine_paint import EDGE


def smooth(t):
    a=np.clip(t,0.,1.)
    return a*a*(3.-2.*a)


def field(plate,sign):
    rng=np.random.default_rng(697+sign)
    # Only the aft rise on each side of the wrapped panel.
    r0,r1=(8,512) if sign>0 else (512,1016)
    sub=plate[r0:r1,32:1586]
    pixels=sub.astype(float)
    v,u=np.mgrid[r0:r1,32:1586]
    x=(u+.5)/819.2-3.305
    d=sign*(.625-(v+.5)/819.2)
    xx,yy=zip(*EDGE)
    lower=np.interp(x,xx,yy)*.05
    def clouds(n,m):
        image=Image.fromarray(np.float32(rng.normal(size=(m,n))))
        return np.asarray(image.resize((sub.shape[1],sub.shape[0]),Image.Resampling.BICUBIC))
    broad=clouds(26,13)
    middle=clouds(63,110)
    speck=clouds(378,135)
    tooth=rng.normal(0.,1.,x.shape)
    end=smooth((x+3.214)/.126)*smooth((-1.42-x)/.337)
    edge=lower-d
    ok=end*smooth((edge+.018)/.031)
    # Coating rubbed across the rolled sheets. Vary the pressure and
    # leave a duller lower margin, especially below the rolled corner.
    span=smooth((edge-.044)/.087)*smooth((d-.027)/.103)*ok
    value=pixels[:,:,0]
    sheen=pixels[:,:,1]
    step=pixels[:,:,2]
    unmarked=smooth((value-97.)/41.)*smooth((198.-value)/29.)
    value+=ok*(1.85*broad+.69*middle+.21*speck)
    change=56.+4.9*broad+3.16*middle+2.06*speck
    change-=15.*smooth((-x-2.79)/.23)
    change*=1. if sign>0 else .794
    sheen-=span*unmarked*change
    # Keep the small heads distinct inside a moving reflection.
    fleck=smooth((abs(step-128.)-3.)/17.)*span
    sheen+=fleck*(23.1+4.4*speck)
    step+=1.82*middle*span+.51*speck*span
    step+=fleck*np.clip(.29*(step-128.),-9.,9.)
    # Interrupted rubbed lower join and occasional chips next to the
    # front transverse break. No claim of a particular count or spacing.
    def mark(a,col):
        amount=np.clip(ok*a,0.,1.)[:,:,None]
        pixels[:]+=amount*(col-pixels)
    def oval(cx,cy,rx,ry):
        return np.exp(-((x-cx)/rx)**2-((d-cy)/ry)**2)
    worn=np.exp(-((edge-.009)/.009)**2)
    mark(worn*(.264+.12*broad+.29*middle+.21*tooth),(107.,154.,92.))
    mark(worn*(.146-.085*broad-.26*middle-.105*tooth),(214.,88.,153.))
    for j in range(42):
        a=rng.uniform(-2.986,-1.917)
        b=.05*np.interp(a,xx,yy)-rng.uniform(.001,.013)
        dab=oval(a,b,rng.uniform(.002,.017),rng.uniform(.00083,.00236))
        col=(94.,128.,97.) if j%3 else (238.,83.,174.)
        mark(dab*rng.uniform(.17,.86),col)
    for a,b in [(-2.570,.093),(-2.502,.108),(-2.798,.119),(-2.454,.127),
                (-2.382,.211),(-2.331,.205),(-2.281,.194),(-2.215,.184),
                (-2.387,.169),(-2.387,.237),(-2.422,.230)]:
        if sign<0:continue
        # Recoat the centres already present in rise_art. Within the
        # narrow join the centres have moved slightly with the seam.
        if abs(a+2.404)<.021:a-=.008
        worn=oval(a,b,.014,.011)
        mark(worn*(.26+.09*speck),(113.,158.,98.))
        mark(oval(a,b,.0047,.0042)*.875,(69.,177.,76.))
        mark(oval(a+.0011,b+.0013,.0032,.0028)*.855,(231.,67.,157.))
    sub[:]=np.uint8(np.clip(np.rint(pixels),0,255))


def main(root):
    with Image.open(root/'V55-rise.png') as im:
        assert im.size==(4096,1024) and im.mode=='RGB'
        plate=np.array(im)
    for sign in (1,-1):field(plate,sign)
    Image.fromarray(plate).save(root/'V69-spine.png',compress_level=6)


if __name__=='__main__':main(Path(sys.argv[1]))
