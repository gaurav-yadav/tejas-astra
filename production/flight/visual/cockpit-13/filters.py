"""Small panel in an unused strip of the original C08 sheet.

Use mask positions in the same provisional art frame as the recessed lenses.
No words are supplied by the photographs and these marks have no behaviour.
"""
import numpy as np

PATCH = ('panel','filters',18,1570,336,306)


def artwork():
    w,h = PATCH[4:]
    yy,xx = np.ogrid[:h,:w]
    x = 56*(xx/(w-1)-.5)
    y = 51*(.5-yy/(h-1))
    rng = np.random.default_rng(1903)
    grain = rng.normal(size=(h,w))
    brush = rng.normal(size=(h,1))
    def pix(v):
        return np.clip(np.rint(v),0,255).astype('uint8')
    def bar(x,y,hx,hy,t):
        return np.clip(.5+(hx-abs(x))/t,0,1)*np.clip(.5+(hy-abs(y))/t,0,1)

    pigment = 1.4*grain+.48*brush + .94*np.sin((x+.52*y)*.39)
    rgb = np.array((42.,48.,52.))+pigment[...,None]
    rough = 144+6*grain+.96*brush
    metal = np.full_like(rough,7.)
    height = 128+2.7*grain
    # Unlit smoke filters, with a subdued edge on the three tinted returns.
    for col,(cx,warm) in enumerate(((-16.4,2),(-1.6,4),(17.,0))):
        for row in range(5):
            cy = -13.4+row*5.7
            dx,dy = x-cx,y-cy+.11
            mask = bar(dx,dy,5.62,1.84,.21)
            light = 1.9*np.exp(-((dy-.91)/.23)**2)+.48*grain
            hue = (20.,24.,26.) if row!=warm else (38.,24.,22.)
            read = (126.,86.,65.) if row==warm else (54.,60.,62.)
            # Short dabs at the scale of observed paint. No guessed wording.
            marks = 4+((row+col*2)%4)
            mark = np.zeros_like(grain)
            for i in range(marks):
                a = (i-(marks-1)*.5)*.91
                shift = .42 if (i+row)%3 == 0 else 0.
                mark += bar(dx-a,dy-shift*.12,.185+.05*((i+col)%3),.53-shift*.35,.14)
            if (row+col)%4 == 1:
                mark += bar(dx,dy+.83,1.32,.11,.14)
            tint = hue + light[...,None]
            tint += mark[...,None]*(np.asarray(read)-hue)
            blend = mask[...,None]
            rgb += blend*(tint-rgb)
            rough += mask*(78+.65*col+1.8*grain-rough)
            metal *= 1-mask
            height += mask*(128+grain*.36-height)
    # Pale separator lines and short index ticks on the surround.
    marks = np.zeros_like(grain)
    for cx,width in ((-9.,15.5),(17.,7.45)):
        marks += bar(x-cx,y-15.71,width,.16,.19)
        marks += bar(x-cx,y+19.62,width,.16,.19)
        for sign in (-1,1):
            marks += bar(x-cx-sign*(width-.16),y-16.23,.16,.63,.17)
    for cx in (-16.4,-1.6,17.):
        marks += bar(x-cx,y-17.8,2.5,.29,.18)
    f = .49*np.clip(marks,0,1)
    rgb += f[...,None]*(np.array((141.,145.,139.))-rgb)
    height += 4*f
    packed = np.stack((np.full_like(rough,255),rough,metal),axis=2)
    return pix(rgb),pix(packed),np.zeros((h,w),dtype='uint8'),pix(height)

TOGGLES = ('panel','posts',386,1570,264,156)


def surround():
    """Faint etched registration fragments to either side of the switch collars."""
    w,h = TOGGLES[4:]
    yy,xx = np.ogrid[:h,:w]
    x = 52*(xx/(w-1)-.5)
    y = 31*(.5-yy/(h-1))
    rng = np.random.default_rng(715)
    grain = rng.normal(size=(h,w))
    lines = np.zeros_like(grain)
    wear = np.zeros_like(grain)
    for i,cx in enumerate((-17,0,17)):
        u = x-cx
        gap = np.hypot(u,y)
        mark = np.clip(1-(abs(gap-6.53)-.1)*5,0,1)
        extent = 2.6 if i==1 else 1.73
        lines += mark*np.clip((extent-abs(u))*4,0,1)
        for j in range(4+i):
            dx = .94*(j-(3+i)*.5)
            aperture = np.clip((.41-abs(u-dx))*4,0,1)
            lines += aperture*np.clip((.89-abs(y-10.5))*(2.6-(j%3)*.53),0,1)
        wear += np.exp(-((gap-5.9)/1.36)**2)*(.55+.32*np.sin(u*.48+1.43*i))
    f = np.clip(lines,0,1)
    shade = grain*1.64+2.25*wear+1.4*np.sin(x*.57+y*.2)
    rgb = np.array((37.,41.,45.))+shade[...,None]+f[...,None]*np.array((108.,105.,94.))
    finish = np.stack((np.full_like(f,255),145+3.5*grain-16*wear-9*f,np.full_like(f,6)),axis=2)
    cast = lambda a:np.rint(a).clip(0,255).astype('uint8')
    return cast(rgb),cast(finish),np.zeros_like(f,dtype='uint8'),cast(128+2*grain+5*f)
