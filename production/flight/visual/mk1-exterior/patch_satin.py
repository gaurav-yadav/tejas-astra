"""V67 · pale catches and small patches beside the keel.

f20533 and f20535 suggest a broad faint patch on the starboard side
with points around the edge. The port field is less distinct. Rework
those areas of V65 only. Keep centre and feather mask intact.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image


def rolloff(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def patch(pixels,sign):
    ny=517 if sign<0 else 1570
    sub=pixels[ny:ny+(340 if sign<0 else 227),600:1032]
    y,x=np.ogrid[ny:ny+len(sub),600:1032]
    x=(x+.5)/1200.-.5
    y=(y+.5)/1200.-.96
    r=sub[:,:,:3].astype(float)
    def put(t,value):
        r[:]+=np.clip(t,0,1)[:,:,None]*(value-r)
    def at(cx,cy,rx,ry):
        return ((x-cx)/rx)**2+((y-cy)/ry)**2
    def mask(cx,cy,rx,ry,fillet):
        u=np.abs(x-cx)-rx+fillet
        v=np.abs(y-cy)-ry+fillet
        return np.hypot(np.maximum(0.,u),np.maximum(0.,v))+np.minimum(0.,np.maximum(u,v))-fillet

    # Lift the old dark centre and the printed pale strip out of the paint.
    # Keep a little of the older finish around the footprint.
    right=sign<0
    cx,cy=(.187,-.409) if right else (.238,.469)
    rng=np.random.default_rng(6713+sign)
    def mottling(w,h):
        tile=Image.fromarray(rng.normal(size=(h,w)).astype(np.float32))
        return np.asarray(tile.resize((r.shape[1],r.shape[0]),Image.Resampling.BICUBIC))
    broad=mottling(5,4)
    fine=mottling(44,78)
    tooth=rng.normal(size=r.shape[:2])
    field=np.stack((167.+2.3*broad+1.4*fine+1.8*tooth,
                    129.+5.*broad+3.*fine+2.*tooth,
                    128.+.5*fine+.5*tooth),2)
    wipe=mask(cx+.007,cy+.002,.087,.071,.018)
    put(rolloff((.016-wipe)/.017),field)
    # A faint, slightly larger outline. The port one fades into the paint.
    mid=(.198,-.38,.115,.115) if right else (.237,.461,.110,.080)
    d=mask(*mid,.009)
    fade=rolloff((.009-d)/.018)
    r[:,:,1]+=fade*(6.*broad+4.)
    put(np.exp(-((d-.0027)/.00135)**2)*(.42+.215*broad),(190.,98.,139.))
    put(np.exp(-(d/.0018)**2)*(.38 if right else .23)*(1.+.29*fine),(105.,149.,92.))
    # Interrupted pale catches on the brighter side. The roll doesn't
    # resolve a repeat count or lettering at this scale.
    x0,y0,w,h=mid
    for i in range(16):
        if i in ((1,4,13) if right else (0,1,3,6,7,10,14)):continue
        u,v=(i%4)/4.,i//4
        a,b=[(u,0.),(1.,u),(1-u,1.),(0.,1-u)][v]
        a=x0+(2.*a-1)*(w-.011)
        b=y0+(2.*b-1)*(h-.011)
        k=rng.uniform(.004,.0068)
        put(np.exp(-at(a,b,k,k)),(102.,156.,86.))
        light=rng.uniform(.68,1.26) if right else rng.uniform(.12,.50)
        put(np.exp(-at(a-.001,b-.002,k*1.17,k*.81))*light,(252.,55.,178.))
        if i in (2,7,11,14):
            put(np.exp(-at(a-.009,b-.007,.007,.002))*light*.65,(239.,98.,154.))
    allowed=sub[:,:,3]==255
    sub[:,:,:3][allowed]=np.uint8(np.clip(np.rint(r[allowed]),0,255))


def main(art):
    with Image.open(art/'V65-patina.png') as source:
        assert source.mode=='RGBA' and source.size==(3072,2304)
        pixels=np.array(source)
    for sign in (-1,1):patch(pixels,sign)
    Image.fromarray(pixels).save(art/'V67-fields.png',compress_level=7)


if __name__=='__main__':main(Path(sys.argv[1]))
