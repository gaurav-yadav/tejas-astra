"""V74. Shoulder inscriptions and the weathered line below them.

Photo evidence is positional only. The matte comes from our packed V04
lettering. Signed red, green and blue departures affect pigment, roughness
and apparent height. Alpha carries only the two words on each side.
"""
import hashlib
from pathlib import Path
import sys
import numpy as np
from PIL import Image

# Physical space of the existing model projection, not aircraft measurements.
X0=-2.700
WIDTH=3.072
HALF=1.024
NEUTRAL=(128,128,128,0)
SIZE=(3072,2048)
MATTE='c5cf693a10804758a5d9fe14a4211d05c424f9e6a3d294a3f568bb68d6e3d481'


def sat(x):
    return np.clip(x,0,1)


def bell(x):
    return np.exp(-x*x)


def stamp(text,x,y,sg,cx,cy,angle,width,height):
    # The port side reads towards the tail. Reverse the local X
    # direction for the far side to preserve the reading direction.
    c,s=np.cos(angle),np.sin(angle)
    dx=x-cx
    dy=y-cy
    u=.5-sg*(dx*c+dy*s)/width
    v=.5+(dy*c-dx*s)/height
    px=np.clip(u*text.shape[1],0,text.shape[1]-1).astype(np.int32)
    py=np.clip(v*text.shape[0],0,text.shape[0]-1).astype(np.int32)
    return text[py,px]


def strip(plate,text,side):
    from field_dabs import noise
    r=np.random.default_rng(7412+side)
    sg=1-2*side
    a,b=335,2782
    start,stop=630,967
    j=slice(1024-stop,1024-start) if not side else slice(1024+start,1024+stop)
    x=(np.arange(a,b,dtype='f')[None,:]+.5)*.001+X0
    y=sg*(1.024-(np.arange(j.start,j.stop,dtype='f')[:,None]+.5)*.001)
    mask=sat((x+2.354)/.097)*sat((.072-x)/.099)*sat((y-.631)/.062)*sat((.966-y)/.037)
    drift=noise(x,y,17,9,7430+side)
    speck=noise(x,y,72,42,7440+side)
    grain=r.standard_normal(mask.shape,dtype='f')
    ink=np.zeros_like(mask)
    for xy in [(-.358 if not side else -.433,.901,.065,.174,.043),
               (-1.776,.796,.028,.174,.048)]:
        ink+=stamp(text,x,y,sg,*xy)
    ink*=sat(.91+.047*speck+.024*drift+.042*grain)
    # Both views of the inboard seam show quiet stretches between
    # intermittent pale points. No specific count is implied.
    def lane(k):
        return np.interp(k,[-2.382,-1.863,-1.726,-1.474,-1.033,-.482,.116],
                           [.827,.836,.839,.832,.852,.931,.960])
    # At left the existing V10 line takes over. The other side has
    # no highlight here. Follow it to the transverse break instead.
    transfer=sat((x+1.811)/.019) if not side else sat((x+2.043)/.011)
    d=y-lane(x)
    broken=sat(.46+.27*drift+.22*speck+.066*grain)
    stained=bell((d+.0038*speck)/.017)*broken
    wipe=bell((d-.011+.003*speck)/.008)*sat(.38-.52*drift+.25*speck)
    line=bell(d/.00116)*(.61+.39*broken)
    # Only a few spots catch the light at normal viewing distance.
    accent=np.zeros_like(ink)
    hole=accent.copy()
    for xx in np.arange(-2.26,-.015,.043):
        if r.random()<.22:continue
        px=xx+r.uniform(-.0016,.0016)
        py=lane(px)-.0084+r.uniform(-.0009,.0009)
        jj=slice(max(0,round(1000*(px-X0))-a-10),round(1000*(px-X0))-a+11)
        rr=np.hypot(x[:,jj]-px,(y-py)*1.19)
        small=r.uniform(.0019,.0031)
        hole[:,jj]+=bell(rr/small)*r.uniform(.44,1.)
        accent[:,jj]+=bell((rr-small*1.21)/.00123)*r.uniform(.16,.99)
    mug=bell((x+1.60)/.225)*bell((y-.812+.003*drift)/.041)*broken
    rub=bell((x+.61)/.162)*bell((y-.918+.006*speck)/.034)*broken
    tone=-16*stained-26*line-50*hole+67*accent+16*wipe-12*mug+16*rub
    sheen=28*stained+33*line+24*hole-51*accent-26*wipe+26*mug-28*rub
    relief=-37*line-58*hole+19*accent
    art=np.stack([tone*transfer,sheen*transfer,relief*transfer,ink],axis=-1)
    plate[j,a:b]=np.clip(np.rint(NEUTRAL+art*mask[...,None]),0,255).astype('uint8')


def main(art):
    source=art/'V74-source.png'
    assert hashlib.sha256(source.read_bytes()).hexdigest()==MATTE
    with Image.open(source) as im:
        assert im.mode=='L' and im.size==(1024,256)
        text=np.asarray(im.resize((302,64),Image.Resampling.LANCZOS),dtype='f')
    plate=np.empty((SIZE[1],SIZE[0],4),dtype='uint8')
    plate[:]=NEUTRAL
    for i in (0,1):
        strip(plate,text,i)
    Image.fromarray(plate).save(art/'V74-register.png')


if __name__=='__main__':
    main(Path(sys.argv[1]))
