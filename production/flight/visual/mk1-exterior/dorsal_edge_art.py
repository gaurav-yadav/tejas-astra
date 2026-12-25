"""V76 · Two strips meeting at the base of the dorsal fairing.

Follow the model overlap in the V29 and V10 charts. The natural skin
break between them supplies the contact line. No photo colours or
reflections are baked into these channels.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from spine_paint import EDGE

# Read UV_V10Quarter at the actual overlap of the two evaluated
# surfaces. Its coordinates predate the change in the shoulder curve.
# The two sides differ by a pixel at most at the sampled locations.
BASE=((1790,48.1),(1996,44.6),(2092,44.4),(2199,44.6),
      (2305,44.9),(2404,45.6),(2470,45.4),(2534,45.0),
      (2674,45.5),(2812,46.7),(2943,44.9),(3084,38.3),
      (3166,37.9),(3232,38.5),(3241,38.6))
# Six visible centres between the two groups at the seams. Placement
# relative to these two joins is more stable than apparent pixel pitch.
SPOTS=(.143,.262,.389,.528,.671,.817)


def window(t):
    a=np.clip(t,0.,1.)
    return a*a*(3.-2.*a)


def paint(patch,x,d,sg,top):
    # x increases aft. d increases away from the join on both maps.
    # The fractions here are artwork choices, not aircraft units.
    rng=np.random.default_rng(7664+sg+19*top)
    base=patch.astype(float)
    value,rough,height=base.transpose(2,0,1)
    def noise(w,h):
        field=Image.fromarray(np.float32(rng.normal(size=(h,w))))
        return np.array(field.resize((x.shape[1],x.shape[0]),Image.Resampling.BICUBIC))
    long=noise(34,6)
    short=noise(106,21)
    fleck=noise(604,54)
    fine=rng.normal(size=x.shape)
    visible=window((x-1850)/150)*window((3232-x)/53)
    side=1. if sg>0 else .63
    def mix(weight,colour):
        a=np.clip(weight,0.,1.)[:,:,None]
        base[:]+=a*(colour-base)
    def oval(cx,cd,rx,rd):
        return np.exp(-((x-cx)/rx)**2-((d-cd)/rd)**2)
    if top:
        # Clear only the previous dense row. Keep the heads belonging
        # to both cross seams and the closer series on the next panel.
        clean=np.stack([164.+1.9*long+1.8*short+2.7*fine,
                        135.+2.6*fleck+2.7*fine,128.+1.6*fine],axis=2)
        mask=window((x-2440)/12)*window((3193-x)/12)
        mix(mask*window((16.-abs(d-29.))/6.),clean)
    # A duller margin with an intermittent firmer edge below it.
    trace=(6.3 if top else 3.2)+.49*long+.66*short
    dark=np.exp(-((d-trace)/(2.75 if top else 2.2))**2)
    # The earlier sheet already has granular wear in the lower strip.
    # Feather it toward cleaner paint between the shorter scuffs.
    gaps=window((long+.9)*.68)
    if top:
        soft=np.exp(-((d-8.)/8.5)**2)
        weight=soft*visible*(.33+.53*gaps)
        wash=np.stack([156.+1.7*long+2.1*short+1.5*fine,
                       138.+1.4*short+1.8*fine,124.+2.5*short+.6*fine],axis=2)
        mix(weight,wash)
    width=visible*side*(.97-.61*gaps)
    mix(dark*width*(.57+.061*short+.05*fine),[79.,128.,74.])
    rub=width*np.exp(-((d-(10 if top else 12))/(9 if top else 20))**2)
    rub*=.79+.21*long+.117*short
    rough-=rub*(15 if top else 47)
    height+=rub*(1.67*short+1.07*fleck+.45*fine)
    value+=rub*(1.75*long+1.8*fleck+.61*fine)
    # The pale marks along the lower break occur in short, separated
    # groups. The bright sweep through f02530 comes from lighting.
    for cx,w,amount in [(1996,31,.53),(2268,35,.44),(2423,39,1.),
                        (2508,88,.94),(2711,43,.72),(2771,64,1.),
                        (2894,72,.76),(3029,41,.67),(3178,30,.68)]:
        loc=cx if sg>0 else cx+rng.uniform(-31,31)
        a=oval(loc,trace+1.8,w,8.7)*width*amount
        mix(a*(.64+.14*short+.18*fleck+.21*fine),[206.,76.,141.])
        for j in range(9):
            u=rng.uniform(-w,w)+loc
            e=rng.uniform(2.,12.5)
            size=rng.uniform(.82,3.6)
            b=oval(u,e,rng.uniform(1.5,14.9),size)*width
            col=(241.,46.,176.) if j%3 else (59.,107.,78.)
            mix(b*rng.uniform(.31,1.22)*amount*(1.+.22*fine),col)
    # Keep the existing dimples on the body. The attached skin has
    # its own line of centres, so do not superimpose a second row.
    for i,t in enumerate(SPOTS if top else ()):
        p=2404.+828.*t
        y=29.+rng.uniform(-1.,1.)
        r=rng.uniform(4.05,5.17)
        gain=rng.uniform(.68,.96)*(1.,.77,.87,.66,1.,.71)[i if sg>0 else 5-i]
        halo=oval(p+.9,y+.6,r*1.86,r*1.84)
        mix(halo*gain*(.55+.13*fleck),[125.,165.,114.])
        rr=np.sqrt((x-p)**2+((d-y)*1.039)**2)
        ring=np.exp(-((rr-r)/1.35)**2)
        mix(ring*gain,[90.,119.,80.])
        face=window((r-rr)/1.48)
        mix(face*gain,[132.+rng.uniform(-23.,21.),86.,140.])
        mix(oval(p-1.02,y+1.28,r*.58,r*.62)*gain,[98.,155.,87.])
        if i in (0,1,4,5):
            mix(oval(p+1.3,y-1.3,r*.53,r*.37)*gain,[226.,54.,173.])
    patch[:]=np.uint8(np.clip(np.rint(base),0.,255.))


def main(root):
    with Image.open(root/'V69-spine.png') as im:spine=np.array(im)
    with Image.open(root/'V68-step.png') as im:body=np.array(im)
    assert spine.shape==(1024,4096,3) and body.shape==(2048,4096,3)
    for sg in (1,-1):
        start=17 if sg>0 else 830
        v,u=np.mgrid[start:start+177,48:1200]
        x=(u+.5)/819.2-3.305
        d=np.interp(x,*zip(*EDGE))*.05-sg*(.625-(v+.5)/819.2)
        paint(spine[start:start+177,48:1200],-1000*x,1000*d,sg,True)
        page=0 if sg>0 else 1024
        v,u=np.mgrid[12:143,144:1570]
        x=u+1680.5
        d=v+.5-np.interp(x,*zip(*BASE))
        paint(body[page+12:page+143,144:1570],x,d,sg,False)
    for panel,file in [(spine,'V76-edge.png'),(body,'V76-shoulder.png')]:
        Image.fromarray(panel).save(root/file,compress_level=6)


if __name__=='__main__':main(Path(sys.argv[1]))
