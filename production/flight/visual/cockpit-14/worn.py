"""Restrained toe and heel wear on the existing C08 sheets."""
import numpy as np


def update(tag, fields, amount=1.):
    if tag not in {'toe:L','toe:R','heel:L','heel:R'} or not 0 <= amount <= 1:
        raise ValueError(tag)
    rgb, rm, lamp, bump = (field.copy() for field in fields)
    if not amount:
        return rgb, rm, lamp, bump
    h,w = bump.shape
    sy, sx = np.ogrid[:h,:w]
    x,y = (sx+.5)/w,(sy+.5)/h
    rng = np.random.default_rng(6211 + (21 if tag[-1]=='L' else 0) + (3 if tag[0]=='h' else 0))
    hand = 1 if tag[-1]=='L' else -1
    # Wear follows two irregular, partly overlapping sweeps. It falls away
    # before the rounded corners. No hole pattern is implied by the marks.
    shift = rng.uniform(-.035,.035)
    def patch(cx,cy,rx,ry,lean):
        return np.exp(-(((x - cx - lean*(y-cy))/rx)**2 + ((y-cy)/ry)**2))
    fine = rng.standard_normal((h,w),dtype=np.float32)
    front = tag.startswith('toe')
    if front:
        contact = patch(.49+shift,.58,.32,.3,hand*.2)
        sheen = patch(.52+shift,.6,.15,.22,-hand*.12)
        tone = 4.1 + contact * 7.0 + sheen * 3.5 + fine*1.05
        rough = -10*contact - 2.4*sheen
    else:
        contact = patch(.47+shift,.41,.22,.4,-hand*.08)
        sheen = patch(.57-shift,.68,.17,.29,hand*.23)
        # A broader rubbed run on the approach to the seat. Keep this
        # variation within the replaceable tread, without painting a shadow.
        band = patch(.48 + shift,.79,.55,.47,-hand*.04)
        edge = np.minimum(np.minimum(x,1-x)*.76,np.minimum(y,1-y))
        lip = np.exp(-((edge-.011)/.006)**2)
        tone = 6. + contact*5. + sheen*4. + fine*.75 + band*21. + lip*18.
        rough = 6. - 13.*contact - 7*sheen - 19.*band - 12.*lip
    n = 15 if front else 24
    for _ in range(n):
        cx,cy = rng.uniform((.25,.27),(.75,.79))
        slope = rng.normal(hand*(1.6 if front else .11),.54 if front else .1)
        line = patch(cx,cy,rng.uniform(.0017,.0055),rng.uniform(.012,.09),slope)
        tone += line*rng.uniform(-5.,10.)
        rough -= line*rng.uniform(4.,18.)
    def add(src, delta):
        return (src.astype('f') + amount*delta).round().clip(0,255).astype(np.uint8)
    result = add(rgb,tone[...,None])
    rm[...,1] = add(rm[...,1],rough)
    # Retain the inherited bite. Soften high points in the polished band.
    bump = add(bump,-.38*(bump.astype('f')-128)*contact)
    # The source swatches use this quantisation. Keep it through the finish
    # so the extra brushwork costs little in the packed Blender copy.
    result=(np.rint(result.astype('f')/2.)*2.).clip(0,255).astype(np.uint8)
    rm[...,1]=(np.rint(rm[...,1].astype('f')/2.)*2.).clip(0,255).astype(np.uint8)
    bump=(np.rint(bump.astype('f')/4.)*4.).clip(0,255).astype(np.uint8)
    return result,rm,lamp,bump
