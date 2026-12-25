"""V68. Draw both shoulder numbers and the paint around the small hoods.

All coordinates are in the existing V6 and V10 art grids. The underlines
and broken seams follow the visible shapes in 0104, f02530 and 0841.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw


def numbers(folder):
    with Image.open(folder/'V6-shoulder.png') as im:
        assert im.mode=='RGB'
        plate=np.array(im)
    assert plate.shape==(1024,2048,3)
    rng=np.random.default_rng(6857)
    for i,sg in enumerate([1,-1]):
        page=plate[512*i:512*(i+1)]
        # Three separate channels. Mask the surviving piece of the old
        # card at the corner. The 2 alone occupies the print channel.
        assert not page[:,:1410,1].any() and not page[:,1670:,1].any()
        page[269:384,1560:1660,0]=255
        page[269:384,1560:1660,2]=255
        mark=Image.new('L',(500,430))
        draw=ImageDraw.Draw(mark)
        def glyph(points,val):
            draw.polygon([(250-5*sg*x,205-5*y) for x,y in points],fill=val)
        glyph([(-24,8),(-21,13),(-15,17),(-10,18),(7,18),(14,17),
               (20,14),(23,10),(23,5),(20,1),(12,-3),(-2,-8),
               (22,-8),(22,-14),(-22,-14),(-21,-9),(-17,-6),
               (6,3),(9,5),(10,8),(7,11),(4,12),(-6,12),(-10,10),
               (-11,6),(-23,6)],222)
        glyph([(-36,-16),(34,-16),(35,-21),(-36,-21)],206)
        x0=4120-(2513 if i==0 else 2490)
        y0=2692-(2293 if i==0 else 2307)
        ink=np.asarray(mark.resize((100,86),Image.Resampling.LANCZOS),float)
        y,x=np.mgrid[:86,:100]
        wear=rng.normal(0,.029,ink.shape)
        wear-=.62*np.exp(-((x-38)/2.3)**2-((y-38)/7.)**2)
        wear-=.41*np.exp(-((x-46)/3.9)**2-((y-41)/6.)**2)
        page[:,:,1]=0
        page[y0-41:y0+45,x0-50:x0+50,1]=np.uint8(np.clip(ink*(1.+wear),0,255))
    Image.fromarray(plate).save(folder/'V68-numbers.png',compress_level=7)


def seams(folder):
    with Image.open(folder/'V56-tabs.png') as im:
        assert im.mode=='RGB' and im.size==(4096,2048)
        plate=np.array(im)
    rng=np.random.default_rng(6805)
    for i in (0,1):
        # x increases toward the tail. v increases down the flank.
        patch=plate[305+1024*i:305+1024*i+388,604:1006]
        v,x=np.mgrid[:388,2284:2686]
        art=patch.astype(float)
        fine=rng.normal(0.,1.,x.shape)
        def stamp(alpha,col):
            a=np.clip(alpha,0.,1.)[:,:,None]
            art[:]+=a*(col-art)
        def rim(t):return np.clip(t,0.,1.)
        old=np.interp(v,[-89,82,240,418],[2292,2334,2366,2385])
        lane=np.interp(v,[0,50,152,238,306,387],[2314,2371,2398,2412,2420,2382])
        d=x-lane
        weight=rim((v-12)/40.)*rim((383-v)/42.)
        # Smoothly shift the existing seam. Restore clean adjacent paint
        # under isolated marks obscured by the old number.
        s=rim((115.-abs(d))/98.)*weight
        # Keep the pale right-hand disc on the associated colour print.
        s*=rim((x-2321.)/32.)
        s=np.minimum(s,np.maximum(0.,(x-2321.)/np.maximum(1.,lane-old)))
        src=np.clip(x-2284-(s*(lane-old)),0.,400.99)
        j=np.int32(src)
        u=(src-j)[:,:,None]
        art[:]=patch[v,j]*(1.-u)+patch[v,j+1]*u
        clean=np.stack((168.+2.8*fine+3*np.sin(.066*v+.055*x),
                        132.+4.7*fine,128.+1.7*fine),2)
        stamp(rim((66-abs(x-2570))/13)*rim((108-abs(v-267))/22),clean)
        def gauss(a,b,w,h):return np.exp(-((x-a)/w)**2-((v-b)/h)**2)
        stamp(weight*np.exp(-((d+1.3)/8.)**2)*(.29+.1*fine),(142.,104.,124.))
        # Shadow at the foot and a worn line leading out from beneath it.
        stamp(gauss(2460,208,76,16)*(.74+.08*fine),(133.,155.,118.))
        stamp(gauss(2516,215,106,6)*(.76+.12*fine),(102.,138.,93.))
        stamp(gauss(2513,222,89,2)*(.72+.09*fine),(221.,99.,146.))
        stamp(gauss(2541,231,66,3)*(.39+.13*fine),(144.,152.,115.))
        stamp(gauss(2517,224,125,15)*(.34+.14*fine),(187.,112.,132.))
        # Short, interrupted catches beside the rising seam. Neither
        # their size nor their count is resolved in the video.
        for j in (61,98,130,167,203,247,308,338):
            px=lane[j,0]+rng.uniform(-9,-3)
            stamp(gauss(px,j,4.7,2.2)*(.55+.08*fine),(125.,122.,102.))
            stamp(gauss(px+2,j-1,2.2,1.4)*rng.uniform(.43,.94),(214.,84.,157.))
            stamp(gauss(px+5,j+2,5.8,1.1)*rng.uniform(.14,.66),(200.,103.,145.))
        stamp(gauss(2432,244,11,1.8)*.54,(117.,147.,110.))
        stamp(gauss(2446,252,3.7,9.2)*.35,(127.,149.,115.))
        patch[:]=np.uint8(np.clip(np.rint(art),0,255))
    Image.fromarray(plate).save(folder/'V68-step.png',compress_level=7)


if __name__=='__main__':
    root=Path(sys.argv[1])
    numbers(root)
    seams(root)
