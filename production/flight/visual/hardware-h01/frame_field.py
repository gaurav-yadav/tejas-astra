"""Original material data in left-bezel coordinates. No sampled photos.
R exposed edge, G deposits, B finish rub. Extents (-225,-18) to (-73,58).
"""
from pathlib import Path
from math import pi, sin, cos, radians
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def generate():
    w,h=3072,1536
    k=w/152
    rng=np.random.default_rng(22174)
    def at(x,y):
        return (round((x+225)*k),round((58-y)*k))
    def field(x):
        z=rng.standard_normal((x,x*2),dtype=np.float32)
        return np.asarray(Image.fromarray(z).resize((w,h),Image.Resampling.BICUBIC))
    def line(channel,points,width,value=255):
        ImageDraw.Draw(channel).line([at(*p)for p in points],int(value),max(1,round(width*k)),joint='curve')
    def arc(channel,x,y,r,a,b,width,value=255):
        path=[(x+r*cos(i),y+r*sin(i))for i in np.linspace(radians(a),radians(b),max(4,round(abs(b-a)*.94)))]
        line(channel,path,width,value)
    def dab(channel,x,y,r,value=255):
        ImageDraw.Draw(channel).ellipse([at(x-r,y+r),at(x+r,y-r)],int(value))
    def data(im):
        return np.asarray(im,dtype=np.float32)/255
    def blank():
        return Image.new('L',(w,h))
    rim,soil,rub,scar=blank(),blank(),blank(),blank()
    corner=[(-209.6,37.5),(-210.6,48.5),(-212.6,54),(-220.6,54),(-223.6,48.5),(-223.6,32.5),(-209.6,32.5),(-209.6,37.5)]
    cover=[(-219.6,35),(-213.6,35),(-212.1,36.5),(-212.1,48.5),(-213.6,50),(-219.6,50),(-221.1,48.5),(-221.1,36.5),(-219.6,35)]
    for path,width,power in [(corner,.375,255),(cover,.369,245),([(-223.44,-18),(-223.44,31)],.423,143),
                             ([(-209.5,47.35),(-97.,47.35)],.299,203),
                             ([(-208.0,32.72),(-96.,32.72)],.279,152),
                             ([(-207.3,37.48),(-106.,37.48)],.41,167),
                             ([(-213.42,34.6),(-213.42,-18)],.26,126)]:
        line(soil,path,.91,148)
        line(rim,path,width,power)
    for i,x in enumerate([-204,-184.6,-167.8,-151,-134.2,-117.4,-98]):
        y=42.68
        dab(soil,x,y,5.18,182)
        dab(rub,x+rng.uniform(-.97,.68),y+rng.uniform(-.7,.7),rng.uniform(2.2,3.05),rng.uniform(153,255))
        # Interrupted contact across the lower corners of frequently touched keys.
        for j in (-1,1):
            u=x+(.5 if i in (0,6) else 1.479)*j
            line(rim,[(u-.43,y-3.264),(u+.73,y-3.246)],.318,196)
    for y in (-12.675,11.975):
        dab(soil,-218.72,y,4.67,204)
        dab(rub,-218.33,y+.32,2.16,242)
        arc(rim,-218.72,y,3.34,153,271,.155,128)
    for x,y,rad in [(-216.6,44.5,3.48),(-218.72,27.,2.238)]:
        arc(soil,x,y,rad+.366,0,360,1.25,223)
        arc(rim,x,y,rad-.315,0,360,.348,242)
        arc(rub,x,y,rad-.969,15,344,.88,187)
        for _ in range(17):
            angle=rng.uniform(0,356)
            arc(scar,x,y,rng.uniform(.5,rad+.98),angle,angle+rng.uniform(3,43),
                rng.uniform(.016,.079),rng.uniform(67,179))
    # Follow the edges of the slotted head. Avoid a bright outline all around it.
    def screw(x,y):
        a=radians(39)
        return -216.6+x*cos(a)-y*sin(a),44.5+x*sin(a)+y*cos(a)
    for j in (-1,1):
        line(rim,[screw(-2.66,.409*j),screw(2.66,.409*j)],.163,239)
        for _ in range(7):
            x,y=rng.uniform(-2.41,2.41),rng.uniform(.405,.582)*j
            line(scar,[screw(x,y),screw(x+rng.uniform(-.32,.22),y+rng.uniform(.066,.366)*j)],
                 rng.uniform(.031,.107),rng.uniform(133,223))
    for _ in range(82):
        x,y=rng.uniform(-222.8,-204),rng.uniform(31.6,52.5)
        line(scar,[(x,y),(x+rng.uniform(-.49,.68),y+rng.uniform(-.62,.31))],
              rng.uniform(.019,.057),rng.uniform(29,163))
    for _ in range(42):
        x,y=rng.uniform(-206,-102.3),rng.uniform(32.69,47.97)
        line(scar,[(x,y),(x+rng.uniform(-1.48,1.56),y+rng.uniform(-.49,.44))],
             rng.uniform(.027,.075),rng.uniform(42,155))
    fine=field(854)
    mid=field(218)
    wide=field(37)
    chip=data(rim.filter(ImageFilter.GaussianBlur(1.18)))
    edge=np.clip(.071+.472*mid+.326*fine+.22*wide,0,1)
    red=chip*edge+data(scar.filter(ImageFilter.GaussianBlur(.63)))*np.clip(.875+.226*fine,.04,1)
    green=data(soil.filter(ImageFilter.GaussianBlur(6.6)))*np.clip(.453+.2*wide+.167*mid+.131*fine,.01,1)
    green+=data(soil.filter(ImageFilter.GaussianBlur(16.1)))*np.clip(.258+.108*wide,.02,1)
    green+=np.clip(fine*.194+mid*.057-.36,0,1)
    blue=data(rub.filter(ImageFilter.GaussianBlur(13.3)))*np.clip(.826+wide*.131+mid*.128+fine*.064,.23,1)
    fade=np.minimum(1.,np.minimum(np.arange(h),np.arange(h)[::-1])/75.).astype('f')
    field_rgb=np.dstack([red,green,blue])*fade[:,None,None]
    return Image.fromarray(np.uint8(np.round(np.clip(field_rgb,0.,1.)*255)))

if __name__=='__main__':
    import sys
    generate().save(Path(sys.argv[1]))
