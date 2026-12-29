"""V86 seat and loose webbing. Keep the two side cushions and original shoulder webs."""
import numpy as np
import twill

TAGS=('pan','lap:L','lap:R')


def seat(tag, colour, surface):
    if tag not in TAGS:
        raise ValueError(tag)
    h,w=(576,896) if tag=='pan' else (464,160)
    if any(tile.dtype!=np.uint8 or tile.shape!=(h,w,3) for tile in (colour,surface)):
        raise ValueError('Use a C09 fabric core in PNG row order')
    x=np.arange(w,dtype='f')[None,:]+.5
    y=np.arange(h,dtype='f')[:,None]+.5
    result=surface.copy()
    if tag!='pan':
        # Lighten the high folds as a whole, retaining the yarns on both ends.
        # A broad field avoids quantisation sparkle on the individual tips.
        level=colour.mean(axis=2)
        r=7
        kernel=2*r+1
        pixels=np.pad(level,r,mode='edge')
        sums=np.pad(pixels,((1,0),(1,0))).cumsum(0).cumsum(1)
        neighbourhood=(sums[kernel:,kernel:]+sums[:-kernel,:-kernel]-
                       sums[kernel:,:-kernel]-sums[:-kernel,kernel:])/(kernel*kernel)
        edge=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y))-.5
        fade=twill._ease(edge,0.,8.)
        strength=fade*(1.+np.clip((neighbourhood-62.5)/56.,-.23,.26))
        offset=strength[...,None]*np.array([16,13,13])
    else:
        # Back out some of C15's straight crosswise sheen only where the
        # cloth is exposed. Leave the raised seam, stitched patches and binding.
        mask,_=twill._pan(x,y)
        phase=y/5.75+.037*np.sin(x*.103+y*.043)+.092*np.cos(x*.015)
        pickup=np.cos(2*np.pi*(x/4.45+.12*phase))
        row=np.cos(2*np.pi*phase)*(.68+.26*pickup)
        depth=mask*np.clip(colour.mean(axis=2)/28.,.26,1.)
        pigment=np.array([-9,-9,-6])
        offset=depth[...,None]*pigment-(mask*3.75*row)[...,None]
        result[...,0]=twill._shift(surface[...,0],-4.15*mask*row,4)
        result[...,1]=twill._shift(surface[...,1],-3.0*mask*row,4)
    return np.clip(np.rint(colour+offset),0,255).astype('uint8'),result
