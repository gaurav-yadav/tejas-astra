"""Paint on the small left projection. Fixed swatches, no additional emission."""
import numpy as np


def finish(tag):
    """The barrel runs along the sheet, the upright across it. Wrap the short seam."""
    if tag not in ('barrel','shank'):
        raise ValueError(tag)
    stem=tag=='shank'
    w,h=(144,94) if stem else (236,94)
    rng=np.random.default_rng(87 if stem else 88)
    yy,xx=np.mgrid[0:h,0:w]
    a,b=(xx/(w-1),1-yy/(h-1)) if stem else (yy/(h-1),xx/(w-1))
    azimuth=a*2*np.pi
    def patch(centre,width,theta,s):
        chord=(2*np.sin(azimuth/2-theta/2))**2
        return np.exp(-.5*(((b-centre)/width)**2+chord/s**2))
    def ease(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    # Powder coat at the lower junction, burnished paint at the elbow and
    # mild darkening between the rings. Do not outline the entire perimeter.
    flecks=rng.standard_normal((h,w))
    if stem:
        base=(101,113,121)
        worn=patch(.78,.18,3.52,.63)+.62*patch(.26,.09,5.94,.5)
        dirt=.72*ease((.19-b)/.17)+.32*ease((b-.88)/.09)+.58*patch(.59,.058,4.94,.4)
        edge=np.exp(-((b-.146)/.027)**2)*patch(.15,.09,4.01,.65)
        edge+=np.exp(-((b-.81)/.015)**2)*patch(.83,.14,2.2,.52)
        roll=0.
    else:
        base=(113,124,129)
        worn=.75*patch(.59,.19,.31,.87)+.46*patch(.76,.11,2.34,.55)
        dirt=.51*patch(.265,.04,-1.21,1.2)+.71*patch(.856,.03,1.2,1.05)
        edge=patch(.497,.006,2.78,.65)+patch(.94,.014,4.5,.44)
        # Short broken ridges on the painted centre. They change roughness
        # more than colour. Count and pitch cannot be read from the photos.
        roll=(1-np.cos(azimuth*28))*ease((b-.544)/.041)*ease((.72-b)/.036)
    chips=ease(edge*(1+.45*flecks)-.31)
    texture=1.2*np.sin(b*17+np.sin(azimuth*6))+.68*np.sin(azimuth*11-b*43)
    tone=1.04*flecks+texture+4*worn-19*dirt+21*chips-2*roll
    colour=np.rint(tone[...,None]+base).clip(0,255).astype(np.uint8)
    response=np.empty_like(colour)
    response[...,0]=255
    response[...,1]=np.rint(162+12*dirt-29*worn-15*chips+8*roll+texture).clip(0,255)
    response[...,2]=np.rint(10+85*chips).clip(0,255)
    height=np.rint(128-3*chips-1.65*roll).astype(np.uint8)
    for page in (colour,response,height):
        if stem:
            page[:,-1]=page[:,0]
        else:
            page[-1]=page[0]
    return colour,response,height
