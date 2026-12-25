"""V41 · a painted warning stencil at each shoulder.

Broken perimeter, four stencilled arrows and two fine charcoal marks follow
the service views at 01:48 and V08. The coordinates describe only our model.
No text or image content is sampled from the footage.
"""
from pathlib import Path
import numpy as np

ART=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
FILE='V41-shoulder.png'
W,H=2560,1024
X0,Z0=1.096,2.18
S=3
CORNER=[(1.148,2.3895),(1.2783,2.466),(1.4315,2.3866),(1.3065,2.2838)]
ARROWS=[
    ((1.3933,2.3886),(1.3316,2.3903),.0078,.0172),
    ((1.2710,2.4034),(1.2074,2.4152),.0075,.0161),
    ((1.2741,2.3891),(1.1759,2.3912),.0079,.0174),
    ((1.2760,2.3713),(1.2094,2.3570),.0076,.0162)]
THIN=[((1.3461,2.4049),(1.2606,2.4211)),
      ((1.3495,2.3723),(1.2620,2.3522))]


def chart(p):
    x,z=p
    return round(S*2000*(x-X0)),round(S*(H-2000*(z-Z0)))


def stencil():
    from PIL import Image,ImageDraw
    blank=lambda:Image.new('L',(W*S,H*S),0)
    ink=blank()
    shadow=blank()
    paint=ImageDraw.Draw(ink)
    pen=ImageDraw.Draw(shadow)
    def line(draw,a,b,width):
        draw.line((chart(a),chart(b)),255,width=round(width*2000*S))
    # Short stencils meet at the tips. Gaps are judged in the image
    # relative to the oval and the upper shoulder, not engineering data.
    corners=np.array(CORNER)
    for j,a in enumerate(corners):
        b=corners[(j+1)%4]
        gaps=[[.246,.518,.816],[.22,.491,.774],[.245,.536,.814],[.201,.484,.759]][j]
        for u,v in zip([0.]+[x+.043 for x in gaps],[x-.043 for x in gaps]+[1.]):
            line(paint,a+(b-a)*u,a+(b-a)*v,.0067)
        x,y=chart(a)
        r=round(.00324*2000*S)
        paint.ellipse((x-r,y-r,x+r,y+r),255)
    for a,b,width,head in ARROWS:
        d=np.array(b)-a
        d/=np.linalg.norm(d)
        n=np.array([-d[1],d[0]])
        q=np.array(b)-d*head
        # Keep the shaft continuous through the shallow notch in the point.
        p=[a+n*width/2,q+n*width/2,q-.0021*d+n*.0083,b,
           q-.0021*d-n*.0083,q-n*width/2,a-n*width/2]
        paint.polygon([chart(v)for v in p],255)
    for a,b in THIN:line(pen,a,b,.00324)
    # The small red canopy symbol sits over the root. Keep three slim
    # strokes and rounded tips. V08 resolves the right tips better than
    # the oblique port photos. Their relative spacing remains provisional.
    def path(points,width):
        paint.line([chart(v)for v in points],fill=255,width=round(width*S*2000),joint='curve')
    def arc(t):
        a=np.array([2.065,2.225])
        b=np.array([2.137,2.277])
        c=np.array([2.229,2.292])
        d=np.array([2.224,2.2221])
        return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
    path([arc(i/42) for i in range(43)]+[arc(0)],.0061)
    for t,x in [(.249,2.132),(.650,2.186)]:path([arc(t),(x,2.2236)],.00437)
    for stroke in [
        [(2.108,2.274),(2.085,2.307),(2.079,2.295),(2.048,2.339)],
        [(2.159,2.277),(2.155,2.313),(2.145,2.303),(2.137,2.349)],
        [(2.204,2.276),(2.219,2.308),(2.224,2.299),(2.242,2.334)]]:
        path(stroke,.00463)
        x,y=chart(stroke[-1])
        r=round(.00453*2000*S)
        paint.ellipse((x-r,y-r,x+r,y+r),255)
    def reduced(image):
        return np.asarray(image.resize((W,H),Image.Resampling.LANCZOS),dtype='float32')/255
    red,dark=reduced(ink),reduced(shadow)
    assert (red*dark).max()<.01
    return red,dark


def sheet():
    from PIL import Image
    red,dark=stencil()
    masks=[]
    for seed in (41410,41411):
        rng=np.random.default_rng(seed)
        def wash(n):
            x=rng.normal(0.,1.,(H//n,W//n)).astype('float32')
            return np.array(Image.fromarray(x).resize((W,H),Image.Resampling.BICUBIC))
        fine=wash(1)
        glaze=.94+.024*wash(23)+.015*wash(6)+.021*fine
        chips=np.clip(1.01-.12*np.maximum((fine+wash(3))-2.11,0.),.56,1.)
        a=red*np.clip(glaze*chips,0.,1.)
        b=dark*np.clip(glaze*.94,0.,1.)
        c=np.clip(a*.65+.42*b,0.,1.)
        masks.append(np.rint(255*np.stack([a,b,c],axis=2)).astype('uint8'))
    rgb=np.vstack(masks)
    assert not rgb[:,[0,-1],:].any() and not rgb[[0,H-1,H,-1],:,:].any()
    return Image.fromarray(rgb)


if __name__=='__main__':
    sheet().save(ART/FILE,compress_level=8)
