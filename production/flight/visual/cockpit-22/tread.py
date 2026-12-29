"""V88 footwell study. Keep the existing marks and change their contrast and response."""
import numpy as np


def _ease(t):
    x=np.clip(t,0.,1.)
    return x*x*(3.-2.*x)


def adjust(tag,colour,response):
    if tag not in ('toe:L','toe:R','heel:L','heel:R'):
        raise ValueError('Choose a C08 toe or heel')
    toe=tag.startswith('toe')
    h,w=(354,348) if toe else (472,288)
    if any(a.shape!=(h,w,3) or a.dtype!=np.uint8 for a in (colour,response)):
        raise ValueError(tag+' C08 RGB and response required')
    y,x=np.ogrid[:h,:w]
    rim=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    # Preserve the old chamfer, seam and pad outline. V85 already carries
    # independent scuffs and transfer on these four skins.
    cover=_ease((rim-1.)/(8. if toe else 11.))
    rough=response[:,:,1].astype('f')
    if toe:
        # Shift toward the darker photographed rubber while leaving the
        # high points a little brighter than the cleats beside them.
        rub=_ease((168.-rough)/33.)
        pigment=-cover[:,:,None]*np.array([13.,11.,9.])*(1.-.14*rub[:,:,None])
        scatter=cover*(6.+5.*rub)
    else:
        # Take back the broad polished band approaching the seat. Keep
        # narrow scratches and the more subdued far end of each plate.
        rub=_ease((163.-rough)/34.)
        tone=_ease((colour[:,:,1].astype('f')-66.)/32.)
        pigment=-(cover*(1.8+5.8*tone+.85*rub))[:,:,None]*np.array([1.,1.,.76])
        scatter=cover*(3.5+10.*rub+2.25*tone)

    def change(a,delta):
        return np.clip(a+2.*np.rint(delta*.5),0,255).astype('uint8')

    finish=response.copy()
    finish[:,:,1]=change(rough,scatter)
    return change(colour,pigment),finish
