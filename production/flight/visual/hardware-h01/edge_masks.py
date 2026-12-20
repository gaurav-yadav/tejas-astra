"""Author finish and legend masks for the MFD edge study. Source photographs
establish classes of controls. No photo pixels are sampled in these textures.
"""
from math import sin,cos,radians,pi
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from key_art import font_shape

def legends():
    # R is the rocker lettering, G is an unlabelled + and - pair, B is BRT.
    n=768
    def panel():
        return Image.new('L',(n,n))
    def ink(im,label,x,y,w,h):
        f=font_shape(label,n*w,n*h)
        im.paste(f,(round(n*x-f.width*.5),round(n*y-f.height*.5)),f)
    def rocker():
        a=panel()
        for y in (.223,.777):
            x=n//2
            b=round(n*y)
            d=ImageDraw.Draw(a)
            d.line([(x-124,b),(x+124,b)],width=16,fill=255)
            if y<.3:
                d.line([(x,b-62),(x,b+62)],width=29,fill=255)
        return a
    a,b,c=rocker(),rocker(),panel()
    ink(a,'CON',.5,.5,.575,.092)
    ink(c,'BRT',.5,.5,.58,.27)
    return Image.merge('RGB',(a,b,c)).resize((384,384),Image.Resampling.LANCZOS)

def optical_edge():
    # Align the five strokes to the inherited square-key centres on both sizes.
    n=3072
    layer=[]
    for step in (16.8,19.47*145/140):
        a=Image.new('L',(n,n))
        d=ImageDraw.Draw(a)
        def pt(x,y):return (round(n*(.5+x/168)),round(n*(.5-y/168)))
        for i in range(-2,3):
            for s in (-1,1):
                x=step*i
                d.line([pt(x-.82*s,57.724*s),pt(x+.21*s,63.181*s)],
                       fill=255,width=round(.385*n/168))
        layer.append(a)
    return Image.merge('RGB',(*layer,Image.new('L',(n,n)))).resize((2048,2048),Image.Resampling.LANCZOS)

def edge_field():
    # Display-local coordinate system. A small amount of broken paint at
    # two vulnerable edges and two mounting tabs. Dirt accumulates in wells.
    size=2048
    k=size/168
    rng=np.random.default_rng(7269)
    red,green,blue,datum=(Image.new('L',(size,size))for _ in range(4))
    def pref(x,y):
        return (round((x+84)*k),round((84-y)*k))
    def stroke(im,p,width,tone):
        d=ImageDraw.Draw(im)
        d.line([pref(*pt)for pt in p],fill=tone,width=max(1,round(k*width)),joint='curve')
    def dot(im,x,y,r,tone):
        d=ImageDraw.Draw(im)
        d.ellipse([pref(x-r,y+r),pref(x+r,y-r)],fill=tone)
    def arc(im,x,y,r,start,stop,width,tone):
        pts=[(x+cos(a)*r,y+sin(a)*r)for a in np.linspace(radians(start),radians(stop),110)]
        stroke(im,pts,width,tone)
    def field(n):
        a=rng.standard_normal((n,n),dtype=np.float32)
        return np.asarray(Image.fromarray(a).resize((size,size),Image.Resampling.BICUBIC))
    def arr(a,r=0.):
        if r:
            a=a.filter(ImageFilter.GaussianBlur(r*k))
        return np.asarray(a,dtype=np.float32)/255
    for s in (-1,1):
        stroke(red,[(-60,72.38*s),(60,72.38*s)],.341,164)
        stroke(red,[(72.32*s,-64),(72.32*s,59)],.278,171)
        stroke(red,[(62.46*s,-60),(62.46*s,59)],.184,159)
        stroke(red,[(-58,62.31*s),(57,62.31*s)],.261,183)
        stroke(green,[(-56,62.84*s),(55,62.84*s)],.89,213)
        stroke(green,[(63.09*s,-60),(63.09*s,58)],.79,203)
        for j in range(-2,3):
            x=16.8*j
            y=67.68*s
            dot(green,x,y,5.21,208)
            dot(blue,x+rng.uniform(-1,1),y+rng.uniform(-1,1),rng.uniform(2.,3.3),rng.integers(151,247).item())
            stroke(red,[(x-2.1,y-3.31),(x+1.76,y-3.28)],.32,203)
        for j in [-3,-1,1,3]:
            x=67.7*s
            y=12.325*j
            dot(green,x,y,4.84,210)
            dot(blue,x+.58,y+.4,2.31,215)
            arc(red,x,y,3.45,103,284,.13,176)
        for a in (-1,1):
            u=60.7*s
            v=75.37*a
            arc(red,u,v,2.282,0,344,.249,236)
            arc(green,u,v,3.08,0,360,1.1,250)
            stroke(red,[(u+s*x,(75.37+y)*a)for x,y in
                        ((-7.385,-4.6),(-4.296,3.68),(-3.19,4.59),(2.837,4.59),(4.21,3.65),(7.24,-4.85))],.263,233)
            for _ in range(24):
                x,y=u+rng.uniform(-3.94,3.94),v+rng.uniform(-3.56,3.56)
                stroke(datum,[(x,y),(x+rng.uniform(-.695,.5),y+rng.uniform(-.69,.5))],rng.uniform(.03,.077),int(rng.integers(29,215)))
            if s>0 and a>0:
                dot(green,66.46,64.71,6.216,253)
                arc(blue,66.46,64.71,6.25,107,325,1.01,215)
            else:
                x,y=67.62*s,61.73*a
                for n in (-1,1):
                    stroke(red,[(x-3.4,y+7.64*n),(x+3.4,y+7.64*n)],.256,192)
                    stroke(green,[(x+4*n,y-8),(x+4*n,y+8)],1.,225)
                    dot(blue,x+.3,y+4.3*n,2.39,238)
    for _ in range(147):
        x,y=rng.uniform(-72.,72.),rng.uniform(63.,71.5)*rng.choice((-1,1))
        stroke(datum,[(x,y),(x+rng.uniform(-1.19,1.52),y+rng.uniform(-.57,.43))],.044,int(rng.integers(49,205)))
    grain,dents,fieldwork=field(1723),field(381),field(46)
    r=arr(red,.052)*np.clip(.092+.411*dents+.266*grain+.18*fieldwork,0,1)+arr(datum,.048)*.797
    g=arr(green,.5)*np.clip(.532+.116*fieldwork+.201*dents+.062*grain,0,1)+arr(green,1.01)*.176
    b=arr(blue,1.057)*np.clip(.81+.12*grain+.122*fieldwork,0,1)
    return Image.fromarray(np.uint8(np.round(np.clip(np.dstack([r,g,b]),0.,1.)*255)))

if __name__=='__main__':
    folder=Path(sys.argv[1])
    legends().save(folder/'switches.png')
    optical_edge().save(folder/'optical-edge.png')
    edge_field().save(folder/'surround.png')
