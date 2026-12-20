"""A local appearance study of the panel under the right sill.
Model placement estimated from V08, not a maintenance drawing.
Only original vector paths and numerical fields are used to make these masks.
"""
from math import pi, cos, sin
from pathlib import Path

X0,Z0,SIZE=2.04,1.40,.96

# Ejection triangle top centre on the current texture and on the visual crop.
# One approximate projection. Residual perspective and skin curvature remain.
def mark(x,y):
    return 2.774+(x-531)*.208/158., 2.193-(y-86)*.19/143.

edge_marks=[
    (198,133),(201,191),(203,251),(204,310),(206,375),(206,450),(209,516),
    (268,533),(330,530),(392,528),(461,525),(533,521),
    (609,469),(580,411),(553,355),(523,297),(495,238),(465,180),(437,121),
    (376,98),(333,99),(290,101),(248,104)]
# Only this much of the silhouette, local to the sampled patch, is replaced.
def boundary():
    p=[]
    def bez(a,b,c,d,steps=14):
        for j in range(steps):
            t=j/steps
            u=1.-t
            p.append(tuple(u**3*v+3*u*u*t*w+3*u*t*t*x+t**3*y for v,w,x,y in zip(a,b,c,d)))
    bez((187,133),(185,105),(201,90),(239,89))
    bez((239,89),(286,87),(349,85),(394,84))
    bez((394,84),(418,83),(432,86),(443,107))
    bez((443,107),(510,231),(579,354),(616,442),30)
    bez((616,442),(642,506),(591,536),(556,537))
    bez((556,537),(428,540),(292,547),(193,554))
    bez((193,554),(194,428),(190,263),(187,133),22)
    return p+[p[0]]

def generate(n=2304):
    import numpy as np
    from PIL import Image,ImageDraw,ImageFilter,ImageFont
    rng=np.random.default_rng(907511)
    def point(x,z):
        return round((x-X0)*n/SIZE),round((Z0+SIZE-z)*n/SIZE)
    def at(x,y):
        return point(*mark(x,y))
    def buf(v=0):
        return Image.new('L',(n,n),v)
    def array(im):
        return np.asarray(im,dtype=np.float32)/255.
    def poly(im,vertices,value):
        ImageDraw.Draw(im).polygon([at(x,y)for x,y in vertices],fill=value)
    def path(im,coords,width,level):
        ImageDraw.Draw(im).line([at(*p) for p in coords],fill=level,
            width=max(1,round(width*.00132*n/SIZE)),joint='curve')
    def dot(im,x,y,radius,v):
        ImageDraw.Draw(im).ellipse([at(x-radius,y-radius),at(x+radius,y+radius)],fill=int(v))
    def field(nx,ny=None):
        a=rng.standard_normal((ny or nx,nx),dtype=np.float32)
        return np.asarray(Image.fromarray(a).resize((n,n),Image.Resampling.BICUBIC))
    def arc(im,x,y,r,a,b,width,v):
        path(im,[(x+r*cos(t),y+r*sin(t))for t in np.linspace(a,b,28)],width,int(v))
    def stack(*planes):
        return Image.fromarray(np.asarray(np.round(255*np.clip(np.dstack(planes),0,1)),dtype=np.uint8))
    # Suppress conflicting rectangular outlines and the false continuation of
    # the raised legacy strip. Keep the roundel, warning triangle and arrow.
    erase=buf()
    clip=[(2.193,1.473),(2.83,1.473),(2.825,1.548),(2.884,1.564),
          (2.927,1.714),(2.886,1.79),(2.787,1.817),(2.734,1.959),
          (2.709,1.992),(2.62,2.164),(2.62,2.211),(2.205,2.210)]
    ImageDraw.Draw(erase).polygon([point(*q) for q in clip],fill=255)
    poly(erase,boundary(),255)
    # Fill mask softened over a few original texels, away from the triangular marking.
    erase=array(erase.filter(ImageFilter.GaussianBlur(6.32)))
    shape=buf()
    loop=boundary()
    poly(shape,loop,255)
    inside=array(shape.filter(ImageFilter.GaussianBlur(1.2)))
    gap,seal,body,paint=buf(),buf(),buf(),buf()
    path(gap,loop,1.06,255)
    path(seal,loop,2.92,255)
    # Follow the intact witness line at either side of the window.
    lower=[point(x,z) for x,z in ((2.212,1.5508),(2.68,1.555),(2.862,1.58))]
    ImageDraw.Draw(gap).line(lower,fill=215,width=6)
    ImageDraw.Draw(seal).line(lower,fill=152,width=9)
    for i,(x,y) in enumerate(edge_marks):
        dot(body,x,y,3.89,91 if i in (0,5,7,15,19) else 59)
    # A fine break with occasional softened, hand-painted returns.
    noise=field(460)
    smudge=field(28)
    broad=field(13)
    edge=array(seal.filter(ImageFilter.GaussianBlur(2.22)))
    seam=array(gap.filter(ImageFilter.GaussianBlur(.79)))
    variation=np.clip(.792+.092*smudge+.141*noise,.51,1.)
    seam*=variation
    # Only the dark angular mark, small ochre witness, and legible first line are resolved.
    poly(body,[(304,181),(335,181),(336,202),(362,197),(331,210),(328,186)],243)
    poly(paint,[(326,300),(338,294),(345,294),(359,298),(374,297),(364,303),(354,305),(340,301),(331,302)],227)
    arc(paint,576,259,8,0,2*pi,2.32,201)
    font_path=Path('/System/Library/Fonts/Supplemental/Arial Bold.ttf')
    font=ImageFont.truetype(str(font_path),72)
    label='ACCESS PANEL FOR'
    test=buf()
    img=Image.new('L',(960,122),0)
    ImageDraw.Draw(img).text((0,0),label,fill=255,font=font)
    img=img.crop(img.getbbox())
    bx,by=at(328,396)
    bx1,by1=at(431,403.1)
    img=img.resize((bx1-bx,by1-by),Image.Resampling.LANCZOS).rotate(2.39,Image.Resampling.BICUBIC,expand=True)
    test.paste(img,(bx,by))
    # Broken marks only. No guesses about the two unreadable lines.
    for y in (413.,424.):
        for x,length in [(330,2),(334,1),(339,4),(345,2),(349,5),(357,4)]:
            path(test,[(x,y),(x+length,y-.2)],rng.uniform(3.05,5.9),int(rng.uniform(121,188)))
    imprint=array(test.filter(ImageFilter.GaussianBlur(.43)))
    black=array(body.filter(ImageFilter.GaussianBlur(.54)))
    yellow=array(paint.filter(ImageFilter.GaussianBlur(.79)))
    tone=.502+.493*yellow-.489*np.maximum(black,imprint*.824)
    relief=.502+.064*inside-.356*seam-.076*edge+.025*black+.034*yellow
    # Primer flecks follow a few fasteners and the outer lip. Dirt concentrates
    # on the downstream side of selected sites. Most of the skin stays quiet.
    abrasion,stain,primer=buf(),buf(),buf()
    path(abrasion,[(356,84),(410,84),(429,91),(439,101)],2.51,184)
    path(primer,[(391,85),(406,85),(424,89),(438,105)],3.31,172)
    path(primer,[(532,274),(543,295),(551,310)],1.47,93)
    path(stain,loop,7.3,61)
    for i,(x,y) in enumerate(edge_marks):
        r=rng.uniform(2.61,4.86)
        hot=i in (0,4,5,6,7,9,15,18,20)
        dot(stain,x,y,r*1.63,rng.uniform(73,175))
        a=rng.uniform(.1,2*pi)
        arc(abrasion,x,y,r,a,a+rng.uniform(.7,4.6),rng.uniform(.73,2.58),rng.uniform(93,245))
        if hot:
            arc(primer,x,y,r+.25,a-.51,a+rng.uniform(1.9,4.4),rng.uniform(.68,2.57),rng.uniform(126,226))
            arc(abrasion,x,y,r+.22,a-.39,a+.74,rng.uniform(.41,2.18),224)
            path(stain,[(x,y),(x-rng.uniform(5.2,39.),y+rng.uniform(-1.3,3.6))],rng.uniform(2.,5.8),134)
    for _ in range(64):
        x,y=rng.choice(loop)
        x+=rng.normal()*2.4
        y+=rng.normal()*2.1
        path(abrasion,[(x,y),(x+rng.uniform(-6,2),y+rng.uniform(-3.2,3.4))],rng.uniform(.32,.95),int(rng.uniform(54,208)))
    fine=field(1388)
    chips=np.clip((array(abrasion.filter(ImageFilter.GaussianBlur(.64)))+.135*edge)*
                  (.713+.392*noise+.329*fine+.304*smudge),0,1)
    ochre=array(primer.filter(ImageFilter.GaussianBlur(.92)))*np.clip(.659+.367*fine+.359*noise+.278*smudge,.14,1)
    dirty=array(stain.filter(ImageFilter.GaussianBlur(5.31)))
    dirty+=.62*array(stain.filter(ImageFilter.GaussianBlur(14.76)))
    dirty=dirty*np.clip(.8+.212*smudge+.176*fine,.21,1.14)
    dirty+=inside*np.clip(.071+.057*broad+.026*smudge+field(33,145)*.021,0,.29)
    pressed=buf()
    for x,y in edge_marks:
        dot(pressed,x,y,7.3,227)
    valley=array(pressed.filter(ImageFilter.GaussianBlur(10.6)))
    ridge=array(pressed.filter(ImageFilter.GaussianBlur(23.4)))
    relief+=.167*ridge-.189*valley
    relief+=inside*np.clip(.016*smudge+.024*broad,-.042,.04)
    return stack(erase,tone,relief), stack(chips,dirty,ochre)

if __name__=='__main__':
    import sys
    shape,wear=generate()
    shape.save(Path(sys.argv[1])/'access.png')
    wear.save(Path(sys.argv[1])/'access-wear.png')
