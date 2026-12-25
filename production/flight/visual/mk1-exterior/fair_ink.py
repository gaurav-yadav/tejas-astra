"""Local colour, sheen and relief for V71. Replace only the two little
side bands on the V58 optional tank map. No photographic pixels used.
"""
from pathlib import Path
import argparse
import numpy as np
from PIL import Image
from tank_paint import SIZE, BOUNDS, WALL, atwall
from surface_art import Sheet
from shell_bands import region, falloff


def paint(coat,side):
    u=lambda x:atwall(x,side)
    v=lambda z:WALL-z
    rng=np.random.default_rng(7101+side)
    base,xx,yy=region(coat,u(-1.462),u(-.358),v(.120),v(-.006))
    x0,y0,w,h=BOUNDS
    dx,dy=w/SIZE[0],h/SIZE[1]
    rows,cols=base.shape[:2]
    axes=(xx[0,0]-dx/2,yy[0,0]-dy/2,dx*cols,dy*rows)
    s=Sheet(axes,(cols,rows),7153+side,scale=5)
    def line(q,width,color):
        s.line([(u(x),v(z)) for x,z in q],width,color)
    def block(q,color):
        s.poly([(u(x),v(z)) for x,z in q],color)
    # Retain the line coming in from the left. Let the upper edge catch
    # a little light. Both large points above remain on the V9 coating.
    line([(-1.465,.044),(-1.399,.044),(-1.336,.063),(-1.229,.079),
          (-1.138,.085),(-.611,.086),(-.512,.079),(-.455,.065),(-.391,.043),
          (-.349,.043)],.0024,(120,145,96))
    block([(-1.34,.038),(-1.32,.058),(-1.216,.076),(-1.136,.082),(-.605,.084),
           (-.515,.071),(-.431,.055),(-.407,.032),(-.499,.015),(-1.28,.009),
           (-1.329,.016)],(182,116,129))
    # Broken dark lip. The ends become broader towards the leading roll.
    lip=[(-1.31,.054),(-1.219,.07),(-1.117,.077),(-.616,.078),
         (-.515,.070),(-.448,.054)]
    line(lip,.013,(118,162,78))
    line([(x,z-.0062) for x,z in lip],.0042,(201,93,165))
    s.dot(u(-.848),v(.085),.008,45,'cup')
    # Position, count and head shapes are graphic approximations.
    for k,(x,z) in enumerate([(-1.295,.041),(-1.033,.040),(-.877,.040),(-.596,.04)]):
        s.dot(u(x),v(z),.0082 if k==3 else .0072,32,'cup')
        line([(x-.002,z+.001),(x+.001,z-.004)],.003,(33,166,41))
    line([(-1.279,.013),(-.699,.013),(-.539,.017)],.003,(213,98,144))
    line([(-.521,.016),(-.462,.02),(-.434,.026)],.002,(203,77,146))
    band=np.array(s.img.resize((cols,rows),Image.Resampling.LANCZOS),np.float32)
    noise=rng.normal(0.,1.,band.shape[:2])
    along=(xx-u(0.))/.893
    height=WALL-yy
    # Press the two tapered breaks and the short central hollow into
    # the height field. A short return faces the light on the lower side.
    # Vary the paint less than the relief, particularly at the centre.
    for x,z in ((-1.217,.063),(-.701,.061)):
        a=np.clip((along-x)/.051,0.,1.)
        ridge=z+.008*a+.002*np.sin(a*np.pi)
        span=falloff(np.maximum(0.,(np.abs(along-x-.022)-.016)/.013))
        d=height-ridge
        well=span*falloff(d/(.009-.003*a))
        lip=span*falloff((d+.006-.002*a)/.004)
        band[:,:,0]+=lip*23.-well*(132.-48.*a)
        band[:,:,1]+=well*48.-lip*34.
        band[:,:,2]+=lip*40.-well*104.
    k=np.clip((height-.029)/.045,0.,1.)
    u1=(along+.941-.018*k**2)/(.032-.010*k)
    v1=(height-.052)/.022
    q=(np.abs(u1)**3.3+np.abs(v1)**3.3)**(1./3.3)
    inside=falloff((q-.58).clip(min=0)/.69)
    slope=np.clip(.48+.31*u1-.29*v1,.12,1.)
    lip=falloff((q-1.14)/.22)
    band[:,:,0]+=lip*19.-inside*(14.+81.*slope)
    band[:,:,1]+=inside*25.-lip*44.
    band[:,:,2]+=lip*39.-inside*(40.+77.*slope)
    band[:,:,0]+=noise*4.1+np.sin(along*28+height*80)*1.84
    band[:,:,1]+=noise*5.8-23*falloff((height-.028)/.014)*falloff((along+.545)/.113)
    band[:,:,2]+=rng.normal(0.,1.4,noise.shape)
    mix=np.clip(np.minimum((.118-height)/.011,(height+.004)/.012),0.,1.)
    mix=mix*np.clip(np.minimum((along+1.45)/.018,(-.366-along)/.014),0.,1.)
    base+=(band-base)*mix[:,:,None]
    # The paired dots have dark rims and pale faces in deep shade.
    # Reduce the contrast of the old stamp and restore a small glint.
    for x in (-1.167,-.667):
        t,xx,yy=region(coat,u(x)-.066,u(x)+.066,v(.191),v(.115))
        wash=np.clip(np.minimum((.066-np.abs(xx-u(x)))/.009,
                                (.037-np.abs(yy-v(.153)))/.008),0.,1.)
        # Soften the high-contrast rings and leave small irregular lips.
        t+=wash[:,:,None]*(np.array([168.,132.,128.])-t)*.52
        t[:,:,1]+=wash*rng.normal(0.,6.,t.shape[:2])
        for j in (-1,1):
            d=np.hypot(xx-u(x)-j*.023,yy-v(.153))
            face=falloff(d/.0153)
            t[:,:,0]+=face*(231.-t[:,:,0])*.93
            t[:,:,1]-=face*29.
            t[:,:,2]+=face*23.
            rim=falloff((d-.014)/.004)
            t[:,:,0]-=rim*(21.+j*4.)
            t[:,:,2]-=rim*13.
            t[:,:,1]-=rim*11.
            flash=falloff(np.hypot(xx-u(x)-j*.023+.005,
                                   yy-v(.153)+.004)/.006)
            t[:,:,1]-=flash*36.
            t[:,:,0]+=flash*28.


def main(folder):
    with Image.open(folder/'V58-bands.png') as source:
        assert source.size==SIZE and source.mode=='RGB'
        t=np.array(source,np.float32)
    for side in (-1,1):paint(t,side)
    Image.fromarray(np.clip(np.rint(t),0,255).astype(np.uint8)).save(
        folder/'V71-strip.png',compress_level=7)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('art',type=Path)
    main(parser.parse_args().art)
