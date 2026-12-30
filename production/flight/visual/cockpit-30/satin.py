"""Nine short grey-ivory catches against dark caps, daylight only."""
import numpy as np

# Amount of the forward facet occupied by the pale insert, as an artistic estimate.
LENGTH=(.57,.63,.59,.54,.61,.58,.54,.66,.60)
BRIGHT=(.93,1.,.96,.98,.91,.97,.94,.99,.95)
BASE=np.array([52.,58.,62.])


def artwork(level=166.,reach=1.):
    # Samples progress from the crown down the face. The lower tenth of the
    # mesh continues to use the original dark swatch. Avoid a pale bottom edge.
    y,x=np.indices((126,126))
    lane=x//14
    lateral=((x%14)-6.5)/4.5
    height=y/125.
    length=np.take(LENGTH,lane)*reach
    bright=np.take(BRIGHT,lane)
    rng=np.random.default_rng(3029)
    def ease(a):
        u=np.clip(a,0.,1.)
        return u*u*(3.-2.*u)
    grain=rng.normal(0.,1.,height.shape)
    curl=(.04+.025*np.cos(lane))*np.square(lateral)
    foot=ease((length-height-.028*curl+.003*grain)/.075)
    edge=.75+.25*ease((1.22-np.abs(lateral))/.48)
    mark=foot*edge
    # Vary the length and the polished centre slightly. Keep the same
    # finish family for both rows. The sides still use their V91 paint.
    glaze=.96+.035*np.exp(-np.square((height-.25)/.12))
    tint=(level*bright*glaze)[...,None]+np.array([3.,2.,-5.])
    paint=BASE+mark[...,None]*(tint-BASE)+grain[...,None]*1.8
    rough=114.+16.*mark-8.*np.exp(-np.square((height-.18)/.14))+grain*2.
    rm=np.stack((np.full_like(mark,255.),rough,4.*(1.-mark)),axis=2)
    high=128.+1.6*mark+.32*grain
    return tuple(np.rint(np.clip(page,0,255)).astype(np.uint8) for page in (paint,rm,high))
