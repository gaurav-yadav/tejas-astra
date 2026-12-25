"""V45 · original left-root finish. Never loads photographic pixels.

Port inboard disc, part of the adjoining step and upper red spot. The
counts, centres, shape of the small impressions and wear are art choices.
Each chart has neutral gutters. R value, G roughness, B height, A local
colour mask. The two masks are independent within the same packed sheet.
"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT=Path(".research/mk1-exterior/art/V45-inboard.png")
SCALE=2560
NEUTRAL=(126,128,128,0)


def bell(x):return np.exp(-x*x)
def sat(x):return np.clip(x,0.,1.)


def colour(*layers):
    return np.uint8(np.clip(np.rint(NEUTRAL+np.stack(layers,axis=-1)),0,255))


def chart(upper):
    # x=.06..86, y=.85..1.25 on the top half.
    # x=-.12..68, z=2.60..2.20 on the bottom half.
    if upper:
        u,v,w,h=91,189,1710,743
    else:
        u,v,w,h=49,232,1949,675
    a=(u+np.arange(w,dtype='f')+.5)/SCALE
    b=(v+np.arange(h,dtype='f')[:,None]+.5)/SCALE
    rng=np.random.default_rng(4581 if upper else 4511)

    def noise(nx,ny):
        q=rng.normal(0,1,(ny,nx)).astype('f')
        return np.asarray(Image.fromarray(q).resize((w,h),Image.Resampling.BICUBIC))

    g=noise(w//2,h//2)
    r=noise(45,70)
    dust=noise(17,11)
    margin=sat(np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1]),
                          np.minimum(np.arange(h),np.arange(h)[::-1])[:,None])/71)
    if upper:
        x=a+.06
        y=b+.85
        p=(x-.318)/.0445
        q=(y-.9885)/.0374
        # A group of short marks wraps around an almost plain grey centre.
        radius=np.hypot(p,q)
        theta=np.arctan2(q,p)
        trim=bell((radius-.992)/.033)
        boundary=bell((radius-.7)/.035)
        core=sat((.72-radius)*39)
        rim=sat((.994-radius)*62)*sat((radius-.685)*62)
        counter=bell((radius-1.039)/.035)
        hole=np.zeros_like(p+q)
        shine=np.zeros_like(hole)
        for i in range(10):
            t=(i+.214)*np.pi/5.+rng.uniform(-.025,.025)
            d=np.hypot(p-.839*np.cos(t),q-.839*np.sin(t))
            hole+=sat((rng.uniform(.073,.091)-d)*45)
            shine+=bell((d-.093)/.021)*(.54+.45*np.cos(2*t))
        fleck=bell((radius-.943)/.018)*np.maximum(0.,np.cos(12*theta+.6)+.12*g)
        light=4.4*g+8.*r+10.7*dust+2.7*np.sin(theta*5)
        ring=104.*rim-165.*hole+(23.+.7*light)*core-79.*trim-87.*boundary+26.*shine
        ring+=rim*(1.8*light-24.)+23.*fleck+15.*counter
        ring+=12.*rim*sat(np.cos(theta*6.-.78))+core*(4.*g-8.*np.cos(theta+1.65))
        ring-=sat(.28*r+.14*g+.6*dust)*bell((radius-1.056)/.073)*31.
        gloss=-60*rim+55*hole-26*core+7*boundary+5*trim-22*fleck
        lift=37*rim-89*hole-68*trim+8*core-59*boundary+11*shine
        mask=81*core+148*rim-109*hole
        # The seam just behind the rectangle continues from the existing
        # field. Dirt and fine abrasion concentrate on its forward return.
        xa=.388
        xb=np.interp(y,[.94,1.055,1.189],[.574,.58,.593])
        ya,yb=.988,1.174
        # End the existing diagonal at the two sides of the rectangle.
        # Coat the old short stroke at its front and the spur near the rule.
        cut=sat((x-xa+.0014)/.0028)*sat((xb+.0015-x)/.003)
        cut=np.maximum(cut,sat((.014-abs(x-xb))/.003)*sat((y-1.166)/.008))
        mask+=255*cut*sat((y-.979)/.007)*sat((1.201-y)/.004)
        dx=np.maximum(np.maximum(xa-x,x-xb),0.)
        dy=np.maximum(np.maximum(ya-y,y-yb),0.)
        edge=np.minimum(np.hypot(np.minimum(abs(x-xa),abs(x-xb)),dy),
                        np.hypot(np.minimum(abs(y-ya),abs(y-yb)),dx))
        wall=bell(edge/.00158)*np.clip(.82+.18*r+.17*dust+.061*g,.15,1.2)
        lip=bell((edge-.0024)/.0015)
        stain=bell((x-.384)/.0118)*bell((y-1.117)/.063)
        stain+=.52*bell((y-1.069+.043*(.39-x))/.0085)*bell((x-.336)/.081)
        stain+=.27*bell((x-.36)/.177)*bell((y-1.133)/.039)
        stain*=sat(.68+.29*r+.17*dust+.15*g)
        strip=bell((y-1.162)/.014)*bell((x-.486)/.17)*sat(.61+.16*g+.31*r)
        # Small marks near the outline. A few catch light and most stay dark.
        pins=np.zeros_like(lift)
        rub=np.zeros_like(lift)
        for start,end,n in [((.401,.999),(.566,.999),5),
                            ((.402,1.026),(.402,1.13),4),((.568,1.026),(.575,1.131),4),
                            ((.402,1.161),(.576,1.161),5)]:
            for j,(cx,cy) in enumerate(np.linspace(start,end,n)):
                rr=rng.uniform(.0017,.00345)
                d=np.hypot(x-cx,y-cy)/rr
                pins+=rng.uniform(.38,.96)*sat((1.12-d)*2.2)
                rub+=rng.uniform(.16,.9)*bell((d-1.24)/.388)
        wear=margin*(3*dust+2.7*r+2.3*g)*np.maximum(strip,stain)
        return (u,v),colour(ring+margin*(-(49-11*sat((x-.566)/.012))*wall+9*lip-58*stain+16*strip-68*pins+53*rub)+wear,
                            gloss+margin*(16*wall+35*stain-28*strip+19*pins-32*rub)+wear,
                            lift+margin*(-86*wall+11*lip-64*pins+11*rub),mask)

    x=a-.12
    z=2.60-b
    # A thin red field, inset dark centre and very small off-centre glint.
    p=(x-.094)/.0432
    q=(z-2.405)/.0315
    radius=np.hypot(p,q)
    theta=np.arctan2(q,p)
    inside=sat((.995-radius)*69.)
    edge=bell((radius-.99)/.047)
    scuff=bell((radius-.803)/.242)*sat(.34*np.sin(theta*9)+.29*r+.12*g)
    breakline=bell((radius-.433)/.061)
    well=sat((.411-radius)*29)
    slot=bell(((p+.047-.215*q)/.066))*sat((.125-abs(q+.027))*44)
    land=bell((radius-.924)/.043)
    cuts=np.zeros_like(radius)
    for angle in (1.23,3.154,4.553,6.155):
        cuts+=bell(np.hypot(p-.813*np.cos(angle),q-.813*np.sin(angle))/.064)
    tone=-69*edge+24*land-48*breakline-92*well+227*slot-48*cuts+43*scuff
    tone+=inside*(4*g+5*r+7*dust+7*np.cos(theta+.72))
    rough=-12*inside+32*edge-16*land-33*well-47*slot-25*scuff
    height=-71*edge+15*land-22*cuts+19*inside-53*breakline-95*well+41*slot
    red=228*inside-106*well-162*slot-41*cuts-46*scuff
    # LA-5018 shows an interrupted line beneath the spot. A dark patch
    # reaches part-way down to the wing. Treat that as tonal variation only.
    row=2.338+.027*x
    w=sat((.646-x)/.11)*sat((x+.085)/.051)*margin
    seat=bell((z-row)/.00156)*sat(.71+.116*g+.23*r+.118*dust)
    returns=bell((z-row+.00225)/.0011)
    dx=x-.024+(.30*(z-2.31))
    across=.026+.091*(z-2.31)
    tab=sat((across-abs(dx))/.003)*sat((z-2.288)/.004)*sat((row-z-.013)/.012)
    taps=np.zeros_like(row+z)
    for j,cx in enumerate(np.linspace(-.04,.604,27)):
        d=np.hypot(x-cx,(z-row+.0103)*1.187)/rng.uniform(.0013,.00274)
        taps+=rng.uniform(.46,1.)*sat((1.12-d)*2.2)
    trail=bell((x-.155)/.397)*bell((z-row+.016)/.012)*sat(.25+.29*r+.09*g)
    tone+=w*(-42*seat+12*returns-(53+2*g+4*r)*tab-72*taps-29*trail)
    rough+=w*(13*seat+19*tab+18*taps+21*trail)
    height+=w*(-47*seat+15*returns-84*taps)
    return (u,v+1024),colour(tone,rough,height,red)


def sheet():
    image=Image.new("RGBA",(2048,2048),NEUTRAL)
    for upper in (True,False):
        xy,data=chart(upper)
        for edge in (data[:3],data[-3:],data[:,:3],data[:,-3:]):
            assert np.all(edge==NEUTRAL)
        image.paste(Image.fromarray(data),xy)
    return image


if __name__=='__main__':sheet().save(OUT)
