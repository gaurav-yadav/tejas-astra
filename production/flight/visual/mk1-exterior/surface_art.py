"""Generate original material data for the visual exterior.

Run from the project environment with Python -B. No image inputs.
R is a linear reflectance multiplier (neutral 168), G is a signed
roughness offset and B is a shallow height field (neutral 128).
Artwork dimensions are in the authored model coordinates.
"""
from math import cos,sin,tau,hypot,atan2
from random import Random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np

BASE=(168,128,128)

class Sheet:
    def __init__(self,bounds,size,seed,scale=2):
        self.x,self.y,self.dx,self.dy=bounds
        self.size=size
        self.scale=scale
        self.w,self.h=[n*scale for n in size]
        self.p=self.w/self.dx
        self.q=self.h/self.dy
        self.img=Image.new('RGB',(self.w,self.h),BASE)
        self.ink=ImageDraw.Draw(self.img)
        self.seed=seed
        self.r=Random(seed)
        self.soot=[]
    def pt(self,x,y):return round((x-self.x)*self.p),round((y-self.y)*self.q)
    def line(self,points,width,color):
        self.ink.line([self.pt(*p)for p in points],fill=color,
                      width=max(1,round(width*self.p)),joint='curve')
    def poly(self,points,color):
        self.ink.polygon([self.pt(*p)for p in points],fill=color)
    def ellipse(self,x,y,a,b,color):
        self.ink.ellipse((*self.pt(x-a,y-b),*self.pt(x+a,y+b)),fill=color)
    def box(self,x,y,w,h,color,r=.0):
        self.ink.rounded_rectangle((*self.pt(x-w/2,y-h/2),*self.pt(x+w/2,y+h/2)),
                                   radius=round(r*self.p),fill=color)
    def trace(self,points,w=.0026,ink=78,depth=60,lip=188):
        self.line(points,w*2.34,(lip,101,147))
        self.line(points,w*1.62,(133,140,99))
        self.line(points,w,(ink,164,depth))
    def hatch(self,x,y,w,h,curve=.006,face=170,edge=109,width=.0022,rough=124):
        for off,tone in [(width*1.55,(181,108,144)),(width,(edge,159,76)),(.0,(face,rough,128))]:
            self.box(x,y,w+2*off,h+2*off,tone,curve+off)
    def dot(self,x,y,r=.0048,dark=60,kind='flush',angle=0):
        # Finite-width painted lip, dished centre and a directional nick.
        q=self.r.random()
        if kind=='small':
            self.ellipse(x,y,r,r,(int(208-q*40),103,146))
            self.ellipse(x,y,r*.69,r*.69,(int(dark+q*41),146,74))
            return
        if kind=='head':
            colors=((1.17,111,152,94),(1.,63,129,63),(.805,204,92,143),(.65,174,99,161))
        elif kind=='dome':
            colors=((1.08,118,142,103),(.9,151,132,122),(.78,167,113,142),(.63,187,96,170),(.32,194,92,196))
        elif kind=='cup':
            colors=((1.1,189,113,152),(1.,93,149,85),(.78,127,120,108),(.59,dark,159,44))
        else:
            colors=((1.,201,99,157),(.825,99,155,65),(.62,min(196,int(140+q*52)),115,130))
        for e,t,u,v in colors:self.ellipse(x,y,r*e,r*e,(t,u,v))
        if kind not in ('cup','dome') and r>=.0048:
            a,b=cos(angle)*r*.45,sin(angle)*r*.45
            self.line([(x-a,y-b),(x+a,y+b)],r*.21,(dark,159,91))
    def run(self,a,b,n,r=.0032,dark=65,kind='small',drop=.08):
        for i in range(n):
            u=i/(n-1) if n>1 else .5
            if self.r.random()<drop:continue
            x,y=[aa+(bb-aa)*u for aa,bb in zip(a,b)]
            self.dot(x,y,r*self.r.uniform(.91,1.10),dark,kind,self.r.random()*tau)
    def streak(self,x,y,length,r,weight=20,dy=.0):
        self.soot.append((x,y,length,r,weight,dy))
    def save(self,path,noise=(3.4,2.4,.95),rough=1.1):
        # Three spatial scales for paint overrun. The field stays independent of
        # screws and brush strokes, leaving the stencils and colour ID untouched.
        output=self.img.resize(self.size,Image.Resampling.LANCZOS)
        rng=np.random.default_rng(self.seed)
        w,h=self.size
        def octave(s):
            dims=(max(2,h//s),max(2,w//s))
            cloud=Image.fromarray(rng.standard_normal(dims,dtype=np.float32))
            return np.asarray(cloud.resize(self.size,Image.Resampling.BICUBIC),np.float32)
        rgb=np.ascontiguousarray(output,dtype=np.float32)
        dirt=np.zeros((h,w),dtype=np.float32)
        L=w/self.dx;H=h/self.dy
        for x,y,length,r,weight,dy in self.soot:
            span=abs(length)
            lx=max(0,int(L*(x-self.x-span*1.3)))
            hx=min(w,int(L*(x-self.x+span*1.3))+1)
            ly=max(0,int(H*(y-self.y-(r*2.8+abs(dy)))))
            hy=min(h,int(H*(y-self.y+(r*2.8+abs(dy))))+1)
            if lx>=hx or ly>=hy:continue
            xx,yy=np.meshgrid(np.arange(lx,hx,dtype=np.float32)/L-(x-self.x),
                              np.arange(ly,hy,dtype=np.float32)/H-(y-self.y))
            t=xx/length
            cross=(yy-dy*t)/r
            dirt[ly:hy,lx:hx]+=weight*np.exp(-cross**2*1.6-np.maximum(0,t)*2.8-np.minimum(0,t)**2*135)
        broad=octave(121)*noise[0]+octave(38)*noise[1]+octave(10)*noise[2]
        grain=octave(4)
        rgb[:,:,0]+=broad+.52*grain-dirt
        rgb[:,:,1]+=(-broad*1.5+1.8*grain+dirt*.6)*rough
        rgb[:,:,2]+=.63*grain
        im=Image.fromarray(np.clip(np.rint(rgb),0,255).astype('uint8'))
        path.parent.mkdir(parents=True,exist_ok=True)
        im.save(path,compress_level=7)
        print(path.name,self.size,path.stat().st_size,'bytes')
