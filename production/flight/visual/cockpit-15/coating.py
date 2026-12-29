"""Small C08 surface studies for V85. Appearance only, no inferred legends."""
import numpy as np

TILES=[('panel','dialUpper',1054,1570,324,158),
       ('panel','dialLower',1054,1757,324,146),
       ('rubber','sleeve',1414,1570,300,300),
       ('paint','enamel',1746,1570,210,210)]


def paint(tag,pages):
    if any(np.any(p) for p in pages):
        raise ValueError('New tiles require a blank area')
    _,_,light,height=pages
    h,w=height.shape
    yy,xx=np.indices((h,w),dtype=float)
    u=xx/(w-1)
    v=1-yy/(h-1)
    noise=np.random.default_rng(1485).standard_normal((h,w))
    if tag=='enamel':
        # The light border is a separate paint colour. Do not tint the
        # white stripe elsewhere on the starboard bank.
        distance=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
        edge=np.exp(-distance*78)*np.clip(.45+.38*noise,.0,1.)
        tone=2.3*noise+2*np.sin(u*17-v*8)+edge*15
        rgb=np.array([103,116,124])+tone[...,None]
        rough=159+noise*6-14*edge
        bump=128+noise*1.4-edge*3
        metal=4.
    elif tag=='sleeve':
        # Longitudinal flutes on the wider part of the dark barrel.
        # V travels from the small diameter end towards the forward edge.
        # The light patch in the DDR photograph is too soft for a legend.
        d=np.clip(np.minimum(v-.30,.785-v)*60,0,1)
        cut=(.5+.5*np.cos(2*np.pi*32*u))**2*d
        wear=.62+.24*np.sin(7*np.pi*v+np.cos(u*8*np.pi))+.12*noise
        x=(u-.342)*51
        y=(v-.135)*52
        patch=np.clip((np.minimum(3.85-np.abs(x+.09*y),
                     4.6-np.abs(y-.06*x))+.13)*5,0,1)
        patch*=np.clip(.85+.08*noise-.19*np.sin(x*5-y*.9)**8,0,1)
        shade=2.1*noise-10*cut+3*wear
        rgb=np.array([33,38,41])+shade[...,None]+patch[...,None]*np.array([159,149,130])
        rough=150+4*noise+cut*25+13*patch
        bump=128+1*noise-27*cut+patch*5
        metal=3.
        # Equal texels at the longitudinal seam.
        for page in (rgb,rough,bump):
            page[:,-1]=page[:,0]
    else:
        raise ValueError(tag)
    def encode(a):
        return np.clip(np.rint(a),0,255).astype('uint8')
    packed=np.stack((np.full_like(rough,255),rough,np.full_like(rough,metal)),axis=2)
    return encode(rgb),encode(packed),light,encode(bump)
