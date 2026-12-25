"""V78 · Faint transverse join across the dorsal coating.

Photo fractions use the first cross line and the forward lip of the
metal surround as landmarks. Keep the actual meeting of the two
existing meshes, the scoop and the upper reflection unchanged.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from spine_paint import lower
from dorsal_edge_art import SPOTS,window

RATE=819.2
FIRST=2.404
OLD=3.232
NEW=3.051


def spot(ax,x,y,r,depth,key):
    # Small dark points with a pale rolled edge. Strength varies along
    # the joins. The source does not resolve an exact count.
    u,v=round(x),round(y)
    a=ax[v-9:v+10,u-9:u+10]
    yy,xx=np.mgrid[v-9:v+10,u-9:u+10]
    l=np.hypot(xx-x,yy-y)
    def mix(mask,colour):
        a[:]+=np.clip(mask*depth,0.,1.)[:,:,None]*(colour-a)
    mix(np.exp(-(l/(r*1.5))**2),[128.,149.,108.])
    mix(np.exp(-((l-r)/1.13)**2),[108.,146.,89.])
    mix(window((r-l)/1.35),[123.+key*7.,91.,142.])
    mix(np.exp(-((xx-x-.69)**2+(yy-y+.73)**2)/(.56*r)**2),[87.,165.,91.])
    mix(np.exp(-((xx-x+.65)**2+(yy-y-.85)**2)/(.42*r)**2),[180.+key*24,72.,152.])


def patch(plate):
    # X in this sheet points toward the nose. Y follows the curve from
    # the top centreline, independently of the fuselage projection.
    rng=np.random.default_rng(7804)
    a=plate[:,:765].astype(float)
    def col(x):return (3.305-x)*RATE-.5
    def row(d,sg):return (.625-sg*d)*RATE-.5
    def follow(x,sg):return row(lower(-x)-.029,sg)
    def clear(x,y,r):
        u,v=round(x),round(y)
        region=a[v-12:v+13,u-12:u+13]
        j,i=np.mgrid[v-12:v+13,u-12:u+13]
        t=(i-u+13.)/26.
        p=a[j,u-13]*(1.-t[:,:,None])+a[j,u+13]*t[:,:,None]
        p+=rng.normal(size=p.shape)*np.array([1.78,1.39,.85])
        m=window((r+3-np.hypot(i-x,j-y))/4.)
        region[:]+=m[:,:,None]*(p-region)
    # Remove the old stripe while leaving the adjacent V69 grain.
    left,right=53,67
    w=np.linspace(0.,1.,right-left+2)[1:-1,None]
    b=a[:,left-1:left]*(1.-w)+a[:,right:right+1]*w
    a[:,left:right]=b+rng.normal(size=b.shape)*np.array([1.86,1.65,.92])
    for sg in (1,-1):
        for j in range(8):
            y=.036+(lower(-OLD)-.058)*j/7
            clear(col(OLD-.0173),row(y,sg),6.3)
        for t in SPOTS:
            x=FIRST+t*(OLD-FIRST)
            clear(col(x),follow(x,sg),8.)
    # The line is faint in the lower two thirds. Let the underlying
    # paint and its varying sheen come through along most of the join.
    y,x=np.mgrid[:1024,189:228]
    z=.625-(y+.5)/RATE
    line=col(NEW)-1.6*np.sin(z*5)+.68*np.sin(z*12)
    q=x-line
    gate=window((lower(-NEW)-abs(z)-.002)/.019)
    strength=(.67+.089*np.cos(z*22)+.071*rng.normal(size=q.shape))*gate
    strength*=np.where(z>0,1.,.865)
    def ink(shape,c):
        f=np.clip(strength*shape,0.,1.)[:,:,None]
        a[:,189:228]+=f*(c-a[:,189:228])
    ink(.37*np.exp(-(q/5.8)**2),[118.,151.,103.])
    ink(np.exp(-((q-1.92)/1.02)**2),[213.,84.,155.])
    ink(np.exp(-(q/1.51)**2),[82.,154.,68.])
    for sg in (1,-1):
        for j in range(8):
            d=.036+(lower(-NEW)-.058)*j/7
            if j==2:continue
            for k in (1,-1):
                if k<0 and j not in (4,6,7):continue
                y=row(d,sg)
                pos=col(NEW)-1.6*np.sin(sg*d*5)+.68*np.sin(sg*d*12)
                spot(a,pos+k*13.7,y,3.2,rng.uniform(.42,.78),rng.random())
        # The closer setting ahead of the rise is already in place.
        # Continue the lower row from one transverse join to the other.
        for i,t in enumerate(SPOTS):
            x=FIRST+t*(NEW-FIRST)
            spot(a,col(x),follow(x,sg)+rng.uniform(-.76,.76),
                 rng.uniform(3.24,4.21),rng.uniform(.61,.93),rng.random())
        for x in (3.127,3.207):
            spot(a,col(x),follow(x,sg),3.34,rng.uniform(.47,.76),rng.random())
    plate[:,:765]=np.uint8(np.clip(np.rint(a),0.,255.))


def main(root):
    with Image.open(root/'V76-edge.png') as im:a=np.array(im)
    assert a.shape==(1024,4096,3)
    patch(a)
    Image.fromarray(a).save(root/'V78-cross.png',compress_level=6)


if __name__=='__main__':main(Path(sys.argv[1]))
