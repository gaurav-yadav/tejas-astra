"""Paint the new stencil groups. These are visual indices, not instructions."""
import numpy as np

NEW = [('panel','pair',703,1570,164,148),('panel','crossPlate',703,1755,314,58)]


def mark(tag, pages, amount=1.):
    if amount!=1.:
        raise ValueError('Use the complete panel finish')
    source,packed,lamp,heights=pages
    h,w=heights.shape
    iy,ix=np.ogrid[:h,:w]
    if tag=='filters':
        # Preserve the original smoke glass and tint. Lift the tiny index
        # marks a little where they sit inside the existing apertures.
        x=56*(ix/(w-1)-.5)
        y=51*(.5-iy/(h-1))
        strength=np.zeros((h,w))
        for col,(cx,amber) in enumerate(((-16.4,2),(-1.6,4),(17.,0))):
            for row in range(5):
                cy=-13.4+5.7*row
                dx,dy=x-cx,y-cy+.11
                core=(abs(dx)<4.2)&(abs(dy)<1.2)
                threshold=35. if row==amber else 27.
                index=source[...,1].astype('f')
                strength+=core*np.clip((index-threshold)/(51 if row==amber else 31),0,1)
        rgb=source+strength[...,None]*np.array([48,46,41])
        return np.rint(rgb).clip(0,255).astype('uint8'),packed,lamp,heights

    if tag not in {'pair','crossPlate'} or any(np.any(p) for p in pages):
        raise ValueError('Require a clear C08 canvas')
    pair=tag=='pair'
    sx,sy=(24.26,21.86) if pair else (51.98,9.06)
    x,y=sx*(ix/(w-1)-.5),sy*(.5-iy/(h-1))
    pen=np.zeros((h,w))
    def bar(u,v,a,b):
        pen[:]+=np.clip(.5+(a/2-abs(x-u))/.18,0,1)*np.clip(.5+(b/2-abs(y-v))/.18,0,1)
    if pair:
        bar(0,.55,.23,18.6)
        for u in (-5.95,5.95):
            bar(u,8.27,7.18,.26)
            bar(u,-8.5,6.15,.28)
            for v in (-6.,6.):
                bar(u,v,.68,1.17)
                bar(u-2.04,v,.4,.76)
                bar(u+2.04,v,.4,.76)
    else:
        for u in (-9.5,9.5):
            bar(u,0,.26,7.12)
            for side in (-1,1):
                bar(u+side*2.4,2.38,1.73,.31)
                bar(u+side*2.4,-2.38,2.35,.31)
        for u in (-24.,24.):
            bar(u,0,.65,3.7)
    rng=np.random.default_rng(853+int(pair))
    fleck=rng.normal(0,1,(h,w))
    line=np.clip(pen,0,1)*(1-np.abs(fleck)*.09)
    wear=.32*np.cos(x*3.22+y*.69)+1.36*fleck
    def pixel(v):
        return np.rint(v).clip(0,255).astype('uint8')
    base=(24,30,34) if pair else (30,35,38)
    rgb=np.array(base)+wear[...,None]+line[...,None]*np.array([153.,144.,133.])
    rough=156+5.3*fleck-15*line
    rm=np.stack([np.full_like(rough,255),rough,np.full_like(rough,5)],axis=2)
    return pixel(rgb),pixel(rm),lamp,pixel(128+1.1*fleck+line*3)
