"""Original IAF-style paint for this project. No aircraft photo pixels are inputs.
Run with the project's existing Python from the project root. All coordinates are
artist placements on our mesh. Change the example serial here and regenerate.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,random,sys
from functools import lru_cache
out=Path.cwd()/'.research/consolidate-17/art'
out.mkdir(exist_ok=True,parents=True)
serial='LA - 5097'
digits=serial[-2:]
rng=random.Random(17)
AA=2
# Every plate uses model-space coordinates, baked into local loops by finish.py.
# xy origin lower-left. Paired side plates have right above left. On left,
# graphics reflect about the vertical page axis but lettering stays readable.
J={}
fonts=Path('/System/Library/Fonts/Supplemental')
@lru_cache(None)
def font(kind):
    path={'cond':'Arial Narrow Bold.ttf','bold':'Arial Bold.ttf','body':'Arial.ttf','script':'SnellRoundhand.ttc','black':'Arial Black.ttf'}[kind]
    return ImageFont.truetype(str(fonts/path),310,index=1 if kind=='script' else 0)
def color(rgb,a=255):
    if isinstance(rgb,tuple):return rgb
    return tuple(bytes.fromhex(rgb))+(a,)
ink='192734'
dark='243847'
white='f5f2e8'
saffron='e74715'
green='00694d'
red='c62a3b'
yellow='f7b827'
fine=color('263846',123)
metal=color('f0f1e7',73)
dim=color('222c34',98)
ghost=color('edf0e6',54)
light=color('d3dfdb',147)
warm=color('5b4a40',73)
wash=color('5c7281',50)
class Plate:
    def __init__(self,name,width,x0,x1,y0,height,rows=2,reflect=True):
        self.key=name
        self.width=width
        self.height=height
        self.x=x0;self.y=y0;self.fx=x1-x0
        self.rows=rows
        self.scale=width*AA/self.fx
        self.ref=reflect
        self.image=Image.new('RGBA',(width*AA,rows*height*AA))
        self.d=ImageDraw.Draw(self.image)
        J[name]=dict(width=width,height=height*rows,x0=x0,x1=x1,y0=y0,y1=y0+height*AA/self.scale,rows=rows,reflected=reflect)
        self.set(-1)
    def set(self,side):
        self.side=side
        self.rr=1 if self.ref and side>0 else 0
        self.sign=-1 if self.rr else 1
        self.base=AA*self.height*(2 if self.rows>1 and side>0 else 1)
        return self
    def px(self,x,y):
        return (round(self.rr*AA*self.width+self.sign*(x-self.x)*self.scale),round(self.base-(y-self.y)*self.scale))
    def frame(self,x,y,w,h):
        u,v=self.px(x,y)
        a,b=[max(.6,j*self.scale*.5)for j in (w,h)]
        return (round(u-a),round(v-b),round(u+a),round(v+b))
    def rect(self,x,y,w,h,t=None,edge=None,lw=.002,r=0):
        self.d.rounded_rectangle(self.frame(x,y,w,h),radius=round(self.scale*r),fill=color(t)if t else None,outline=color(edge)if edge else None,width=max(1,round(lw*self.scale)))
    def dot(self,x,y,r,t=None,edge=None,lw=.002):
        self.d.ellipse(self.frame(x,y,r*2,r*2),fill=color(t)if t else None,outline=color(edge)if edge else None,width=max(1,round(lw*self.scale)))
    def line(self,xy,c,lw=.002):
        self.d.line([self.px(x,y)for x,y in xy],fill=color(c),width=max(1,round(lw*self.scale)),joint='curve')
    def poly(self,xy,c=None,outline=None,lw=.002):
        if c:self.d.polygon([self.px(x,y)for x,y in xy],fill=color(c))
        if outline:self.line(xy+[xy[0]],outline,lw)
    def seam(self,xy,lw=.003,bright=True):
        if bright:self.line([(x,y-.003)for x,y in xy],ghost,lw*.7)
        self.line(xy,dim,lw)
    def label(self,x,y,w,h,text,fill=ink,face='bold',deg=0):
        # Rasterize only original type. The font files are not distributed.
        f=font(face)
        a,b,c,d=f.getbbox(text)
        im=Image.new('RGBA',(c-a+24,d-b+24))
        ImageDraw.Draw(im).text((12-a,12-b),text,fill=color(fill),font=f)
        im=im.crop(im.getbbox()).resize((max(2,round(w*self.scale)),max(2,round(h*self.scale))),Image.Resampling.LANCZOS)
        if deg:im=im.rotate(deg*self.sign,resample=Image.Resampling.BICUBIC,expand=True)
        u,v=self.px(x,y)
        self.image.alpha_composite(im,(u-im.width//2,v-im.height//2))
    def wheel(self,x,y,r):
        for f,c in [(1,saffron),(.70,white),(.376,green)]:self.dot(x,y,r*f,c)
    def bolts(self,a,b,num,r=.0038,col=fine):
        for i in range(num):
            t=i/max(num-1,1)
            u=a[0]+t*(b[0]-a[0]);v=a[1]+t*(b[1]-a[1])
            self.dot(u,v-.0016,r*1.2,metal)
            self.dot(u,v,r,col)
    def micro(self,x,y,n=4,w=.106,alpha=134):
        for i in range(n):
            a=x
            while a<x+w-.008:
                size=min(x+w-a,rng.uniform(.0098,.041))
                self.line([(a,y-.009*i),(a+size,y-.009*i)],color('203646',alpha),.0048)
                a+=size+.005
    def hatch(self,x,y,w,h,r=.025,low=False):
        self.rect(x,y-.003,w,h,None,ghost,.0027,r)
        self.rect(x,y,w,h,color('7c8b99',18 if low else 28),dim if low else fine,.0027,r)
        if min(w,h)>.079:
            for s in (-1,1):
                self.bolts((x-w*.42,y+s*(h*.5-.011)),(x+w*.42,y+s*(h*.5-.011)),max(2,round(w/.094)),.0028,dim)
    def diamond(self,x,y,r=.122):
        f=color('ce2b52',206)
        self.poly([(x-r,y),(x,y+r*.70),(x+r,y),(x,y-r*.70)],None,f,.0056)
        for s in [-1,1]:
            self.line([(x+s*.025,y),(x+s*.085,y)],f,.007)
            self.line([(x+s*.049,y-.022),(x+s*.089,y),(x+s*.049,y+.022)],f,.006)
    def save(self):
        dest=out/(self.key+'.png')
        self.image.resize((self.width,self.height*self.rows),Image.Resampling.LANCZOS).save(dest,compress_level=5)
        self.d=None; self.image.close()
        print(dest.name,flush=True)
def local(x,y,theta,xy):
    c=math.cos(math.radians(theta));s=math.sin(math.radians(theta))
    return [(x+u*c-v*s,y+v*c+u*s) for u,v in xy]
def id_mark(p,x,y,sz=.9):
    p.label(x,y,.038*sz,.049*sz,'2',color(yellow,218),'bold')
    p.rect(x,y-.029*sz,.066*sz,.006*sz,color(yellow,225))
def triangle(p,x,y):
    for scale,c in [(1,'eeeeeb'),(.66,red),(.45,'fbf6ef'),(.39,red)]:
        p.poly([(x+scale*a,y+scale*b) for a,b in [(-.110,.063),(.110,.063),(0,-.134)]],c)
    p.line([(x-.083,y+.043),(x+.082,y+.043)],color('8a2134',187),.007)
    p.line([(x-.022,y-.018),(x+.022,y-.018)],white,.006)
def rescue(p,x,y,a):
    shape=[(-.245,-.042),(.121,-.042),(.121,-.073),(.237,0),(.121,.073),(.121,.042),(-.245,.042)]
    p.poly(local(x,y,a,shape),yellow,'82551e',.005)
    px,py=local(x,y,a,[(-.054,0)])[0]
    p.label(px,py,.276,.049,'RESCUE','714716','body',a)

def sides():
    p=Plate('Fuselage',6144,-6.35,5.15,1.08,1024)
    for side in (-1,1):
        p.set(side)
        # The visible forward cluster is laid out with the roundel, sill and
        # small existing circular face as anchors. Both sides read outwards.
        p.seam([(4.44,1.44),(4.38,1.756),(4.39,2.12),(4.37,2.239)],.0038)
        p.seam([(2.13,1.406),(2.14,1.78),(2.20,2.12),(2.28,2.242),(3.48,2.22),(4.31,2.191),(4.83,2.127)])
        p.seam([(2.13,1.55),(2.68,1.555),(2.88,1.583),(3.3,1.57),(4.08,1.57),(4.40,1.616)])
        p.seam([(2.56,2.215),(2.54,2.11),(2.6,1.967),(2.69,1.95),(2.79,1.70),(2.76,1.59)])
        p.seam([(3.37,1.58),(3.31,1.693),(3.37,1.79),(3.688,1.885),(4.354,1.89)])
        p.seam([(3.60,2.224),(3.65,2.17),(4.22,2.153),(4.32,2.197)])
        p.bolts((2.33,2.194),(3.53,2.185),17,.0035)
        p.bolts((2.31,1.579),(2.72,1.576),7,.003)
        p.bolts((4.358,1.672),(4.357,2.130),8,.003)
        p.bolts((2.561,2.082),(2.657,1.729),7,.003)
        p.bolts((3.64,2.14),(4.22,2.128),10,.0027)
        p.hatch(2.424,1.826,.348,.357,.036,True)
        p.hatch(4.049,1.766,.216,.16,.027,True)
        p.hatch(3.003,1.64,.193,.099,.026,True)
        p.hatch(4.635,1.69,.152,.109,.024,True)
        p.line([(2.38,2.016),(2.44,2.016),(2.438,1.976),(2.498,1.983)],dark,.005)
        p.micro(2.36,1.819,4,.14,139)
        p.micro(3.588,1.995,4,.145)
        p.micro(4.627,1.72,2,.056)
        p.micro(3.534,1.689,2,.147,111)
        p.line([(3.48,2.047),(3.582,2.047)],yellow,.027)
        p.dot(3.543,1.987,.041,None,fine,.0054)
        for x,y in [(3.959,1.847),(4.138,1.611),(4.25,2.115),(3.74,2.004),(2.61,1.896),(3.236,1.711),(2.237,1.613)]:
            p.rect(x,y,.034,.012,color(yellow,211))
        for x,y in [(4.102,1.577),(4.281,1.983),(4.275,1.667)]:
            p.line([(x-.025,y-.016),(x-.045,y+.024),(x,y+.024)],yellow,.009)
        p.label(3.822,2.112,.372,.159,'Tejas',color('142633',233),'script',1)
        p.wheel(3.115,2.058,.146)
        triangle(p,2.774,2.129)
        rescue(p,3.19,1.859,11.5)
        # Body breaks, shoulder witness and small reference marks.
        p.diamond(1.294,2.383,.119)
        p.line([(1.955,2.263),(2.115,2.263)],red,.008)
        p.line([(1.955,2.263),(1.995,2.298),(2.064,2.313),(2.104,2.302),(2.115,2.263)],red,.007)
        for x,a in [(1.989,-.024),(2.039,-.005),(2.09,.031)]:
            p.line([(x,2.315),(x+a,2.368)],red,.005)
            p.dot(x+a,2.368,.008,red)
        id_mark(p,.675,2.413)
        p.micro(.43,2.435,3,.124,129)
        p.seam([(-5.66,2.502),(-5.65,1.94),(-5.68,1.569)])
        p.seam([(-5.218,2.534),(-5.212,2.393),(-5.12,2.211),(-5.163,1.847),(-5.26,1.536)])
        p.diamond(-5.514,2.221,.132)
        p.hatch(-4.774,2.386,.747,.247,.023,True)
        p.hatch(-4.277,2.454,.191,.113,.014)
        p.hatch(-4.231,2.315,.216,.133,.014)
        p.micro(-4.79,2.215,3,.128,111)
        p.seam([(-4.166,1.545),(-4.06,1.92),(-4.064,2.203),(-4.102,2.516)])
        p.bolts((-5.207,2.468),(-5.16,2.24),6,.0037)
        p.bolts((-5.673,1.692),(-5.653,2.423),13,.003)
        p.bolts((-4.091,1.611),(-4.052,1.952),7,.0033)
        for i,x in enumerate([-3.73,-3.28,-2.55,-2.05,-1.52,-.84,-.095,.62]):
            p.seam([(x-.035,2.58),(x,2.431),(x+.061,2.334)],.003)
            p.seam([(x,1.411),(x+.048,1.81),(x+.055,1.947)])
            if i%2==0:
                p.micro(x+.14,2.448,3,.133)
                p.hatch(x+.18,2.371,.226,.074,.014,True)
                p.bolts((x+.021,2.518),(x+.046,2.386),4,.0034)
        for x,y in [(-3.87,2.351),(-2.54,2.451),(-4.847,1.727),(-.516,2.504)]:
            id_mark(p,x,y,.75)
        for x,y in [(-5.404,1.68),(-5.003,1.776),(-4.461,1.815),(-3.516,1.774),(-3.047,1.68)]:
            p.hatch(x,y,.315,.209,.043,True)
        p.micro(-4.583,1.742,4,.145,135)
        p.bolts((-5.282,1.594),(-3.172,1.589),26,.003)
        if side<0:
            p.rect(4.802,2.117,.034,.098,color('414549',186))
    p.save()

    p=Plate('Cheeks',2048,-1.92,2.08,1.212,512)
    for side in (-1,1):
        p.set(side)
        p.seam([(-1.67,1.688),(-.859,1.712),(-.13,1.729),(.423,1.758),(1.01,1.738),(1.68,1.739)])
        for x in [-1.71,-1.17,-.46,.19,.66,1.203,1.372]:
            p.seam([(x,1.36),(x+.035,1.694),(x+.113,2.01)])
            p.bolts((x+.045,1.481),(x+.068,1.663),5,.0035)
        p.hatch(.369,1.705,.286,.252,.026,True)
        p.hatch(-.893,1.747,.304,.28,.013,True)
        p.micro(.295,1.761,3,.107,113)
        p.hatch(1.105,1.744,.183,.311,.021)
        p.poly([(.574,1.758),(1.684,2.001),(1.646,1.5)],None,color('efab35',221),.006)
        for x,y,a,w,t in [(1.459,1.893,12,.32,'J E T'),(1.466,1.75,0,.354,'D A N G E R'),(1.442,1.612,-13,.302,'I N T A K E')]:
            p.poly(local(x,y,a,[(-w*.5,-.043),(w*.5,-.043),(w*.5,.043),(-w*.5,.043)]),color('c8c3b4',152),color('efae32',226),.005)
            p.label(x,y,w*(.51 if t=='J E T' else .87),.048,t,'b52236','cond',a)
        p.micro(-.026,1.601,4,.103,151)
        p.rect(-.45,1.717,.073,.021,color('ece4ce',176))
        for x in (-1.14,-.617,.113,.476):
            p.rect(x,1.689,.034,.011,color('e2ce9e',194))
    p.save()

def vertical():
    p=Plate('Fin',2048,-6.6,-2.6,2.465,1024)
    for side in (-1,1):
        p.set(side)
        p.seam([(-6.31,4.144),(-5.637,4.119),(-5.173,4.117)])
        p.seam([(-5.839,4.182),(-5.268,3.111),(-5.212,2.807)])
        p.seam([(-5.378,4.169),(-4.604,3.602),(-3.517,2.775)])
        p.seam([(-5.418,2.871),(-4.011,2.867),(-3.416,2.847)])
        p.bolts((-5.786,4.138),(-5.16,4.134),11,.0035)
        p.bolts((-5.346,2.883),(-3.71,2.88),23,.0033)
        p.bolts((-5.953,3.981),(-5.363,2.902),14,.0034)
        p.poly([(-6.392,4.231),(-6.44,4.29),(-5.75,4.403),(-5.495,4.257),(-5.268,4.201),(-5.277,4.167),(-6.402,4.168)],color('364957',193))
        p.poly([(-6.125,4.008),(-5.945,4.257),(-5.662,4.224),(-5.806,4.014)],color('25384d',227),fine,.004)
        p.line([(-5.905,4.23),(-5.711,4.215)],light,.009)
        p.label(-4.982,3.488,.697,.123,serial,ink,'cond')
        id_mark(p,-5.469,3.536,.94)
        id_mark(p,-4.522,3.451,.91)
        x,y=-4.918,3.101
        p.rect(x,y,.491,.343,white)
        p.rect(x-.164,y,.165,.343,saffron)
        p.rect(x+.164,y,.165,.343,green)
        p.micro(-4.125,2.949,4,.146,112)
        p.rect(-5.608,3.482,.024,.012,metal)
        p.dot(-5.494,3.29,.01,light)
        p.hatch(-3.977,2.873,.15,.088,.012,True)
    p.save()
def covers():
    p=Plate('Covers',1536,-1.6,1.6,.333,768,1,False)
    for sign in (-1,1):
        x,y=sign*.728,.947
        a=sign*27
        def mv(u,v):return local(x,y,a,[(u,v)])[0]
        for w in [-.202,-.176,.166,.201]:
            p.seam([mv(w,.595),mv(w,.032),mv(w,-.294)],.006)
            p.bolts(mv(w+.012,-.264),mv(w+.012,.432),12,.0048)
        p.line([mv(-.147,.133),mv(.146,.133)],dim,.004)
        p.line([mv(-.173,-.162),mv(.158,-.162)],dim,.004)
        p.label(x,y,.272,.171,digits,color('233747',226),'bold',a)
        for u in (-.114,.111):
            for v in (.212,.358,-.193):
                p.dot(*mv(u,v),.012,dim,metal,.004)
        p.line([mv(-.128,.175),mv(-.038,.175)],dim,.009)
    p.save()

def planes():
    p=Plate('Wings',4096,-5.56,2.90,0,2048,2,False)
    leading=[(2.44,.79),(2.26,.946),(2.04,1.102),(1.72,1.272),(1.24,1.456),(.78,1.64),(-.15,2.064),(-1.03,2.488),(-1.45,2.7),(-2.39,3.212),(-3.29,3.724),(-3.78,4.004),(-3.93,4.1)]
    for side in (-1,1):
        p.set(side)
        top=side<0
        # Long low-contrast finish changes across neighbouring panels.
        for i in (1,3,5,7,9):
            a,b=leading[i:i+2]
            p.poly([(a[0]+.04,a[1]),(b[0]+.04,b[1]),(b[0]-.247,b[1]),(a[0]-.247,a[1])],color('d0dae2',26 if i!=5 else 18))
        p.seam([(x-.232,y)for x,y in leading],.0056)
        p.poly([(-4.34,2.485),(-3.09,2.513),(-3.30,1.64),(-4.52,1.605)],color('2b4151',13))
        p.poly([(-3.296,1.646),(-3.093,2.51),(-1.491,2.494),(-1.683,1.697)],color('b8c7d3',12))
        for x,y in leading[2:-1:2]:
            p.seam([(x+.056,y),(x-.22,y-.009)],.0034)
        p.seam([(-4.627,1.003),(-4.448,2.03),(-4.359,2.514),(-4.187,3.705),(-4.158,3.921),(-4.317,4.099)],.0047)
        p.seam([(-4.527,1.599),(-3.366,1.64),(-.684,1.741),(.264,1.783)],.0032)
        p.seam([(-4.358,2.48),(-3.026,2.512),(-1.274,2.538)],.0032)
        p.seam([(-3.452,1.032),(-3.304,1.641),(-3.095,2.511),(-2.999,3.357)],.0036)
        p.seam([(-1.864,1.036),(-1.678,1.699),(-1.531,2.487)],.0033)
        p.seam([(-4.333,3.951),(-3.778,3.951)],.004)
        p.seam([(-4.82,2.876),(-4.466,2.855)],.004)
        p.seam([(-5.122,1.346),(-4.644,1.332)],.004)
        p.bolts((-4.575,1.176),(-4.384,2.432),24,.0035)
        p.bolts((-4.321,2.629),(-4.168,3.831),20,.0035)
        for x,y in [(-4.395,2.307),(-4.518,1.526),(-4.261,3.173),(-4.171,3.862)]:
            p.rect(x,y,.06,.019,metal)
            p.rect(x-.005,y,.014,.014,fine)
        if top:
            p.line([(-4.41,1.14),(-2.962,1.176),(-.498,1.276),(.736,1.299),(1.139,1.287)],color('9f303d',140),.0065)
            p.line([(-3.897,1.156),(-3.834,1.411),(-.719,1.49),(.169,1.512)],dim,.0028)
            for x,y in [(-3.661,1.191),(-1.936,1.241),(-.381,1.304),(.597,1.324)]:
                p.micro(x,y,3,.158,132)
            for x,y in [(.223,1.711),(-2.015,.889),(-1.133,.81),(-4.71,1.979)]:
                p.dot(x,y,.049,color('a42b3f',211))
                p.line([(x-.035,y),(x+.035,y)],fine,.008)
                p.dot(x,y,.027,None,dim,.004)
            for x,y in [(-3.162,2.973),(-.051,1.633),(-3.053,1.584),(-2.624,.896),(-4.096,1.222)]:
                id_mark(p,x,y,.87)
            for x,y in [(-4.573,3.397),(-4.833,1.721)]:
                p.micro(x-.115,y,4,.263,141)
        else:
            for x,y,w,h in [(-3.71,2.367,.24,.132),(-2.88,1.407,.33,.214),(-1.64,1.941,.232,.127),(-2.132,2.27,.165,.102)]:
                p.hatch(x,y,w,h,.014,True)
            for x,y in [(-2.52,2.011),(-3.681,3.538),(-2.632,1.246),(-4.008,2.009)]:p.micro(x,y,4,.152)
        p.wheel(-3.947 if top else -3.96,3.322 if top else 3.339,.166 if top else .161)
    p.save()

def dorsal():
    p=Plate('Deck',4096,-6.35,5.15,-1.077,768,2,False)
    for side in (-1,1):
        p.set(side)
        if side<0:
            for x,w in [(-5.342,.414),(-4.427,.612),(-3.207,.893),(-2.2,.776),(-1.568,.791),(-.677,.709),(.215,.598),(1.139,.431),(1.606,.341),(2.011,.412)]:
                p.seam([(x-.063,-w),(x,-.21),(x,.21),(x-.063,w)],.0034)
                p.bolts((x+.024,-.226),(x+.024,.226),7,.004)
            for s in (-1,1):
                p.seam([(-3.308,s*.37),(-1.736,s*.33),(.61,s*.309),(1.65,s*.244),(2.18,s*.257)],.0043)
                p.hatch(-2.027,s*.541,.378,.222,.044,True)
                p.hatch(-.235,s*.483,.309,.123,.031,True)
                for x,y in [(-2.931,.362),(-.131,.348),(1.186,.313)]:p.rect(x,s*y,.044,.023,color(yellow,191))
                p.micro(-.318,s*.398,2,.18,131)
                p.bolts((-3.318,s*.388),(-2.385,s*.375),16,.0043)
            p.hatch(.626,0,.38,.231,.072,True)
            p.line([(1.876,-.043),(1.892,0),(1.876,.043)],yellow,.016)
        else:
            for x,w in [(-5.532,.46),(-5.021,.573),(-4.43,.641),(-3.51,.81),(-2.905,.89),(-2.572,.96),(-.265,.90),(.083,.896),(.946,.785),(1.777,.603),(4.317,.372)]:
                p.seam([(x-.035,-w),(x,-.15),(x,.15),(x-.035,w)],.0042)
                p.bolts((x+.029,-w*.83),(x+.029,w*.83),13,.005)
            for s in (-1,1):
                p.seam([(-5.623,s*.203),(-4.012,s*.313),(-2.638,s*.405)],.0046)
                p.seam([(-.344,s*.387),(.313,s*.406),(1.74,s*.339),(4.288,s*.268)],.0039)
                for x,y,w,h in [(-4.729,.17,.421,.231),(-4.027,.213,.486,.267),(-3.769,.497,.441,.167),(-3.191,.219,.317,.244),(.441,.192,.534,.217),(1.282,.166,.404,.223),(2.514,.402,.447,.163),(3.515,.342,.491,.091)]:
                    p.hatch(x,s*y,w,h,.04)
                p.rect(-2.773,s*.157,.119,.05,fine,None,.003,.013)
                p.micro(-3.282,s*.225,4,.183,154)
                p.micro(.313,s*.203,4,.202,124)
                p.dot(.949,s*.435,.059,dim,metal,.006)
                p.dot(.949,s*.435,.031,dark)
                p.rect(-4.104,s*.18,.061,.028,color(yellow,208))
            for x,z in [(-3.65,.18),(-.077,.067),(1.588,.09)]:
                p.dot(x,0,z,wash,fine,.006)
                p.dot(x,0,z*.82,None,metal,.005)
            p.hatch(4.506,0,.243,.301,.033,True)
    p.save()

def running_trim():
    # Two small repeating panels along the visible metal, no photo textures.
    p=Plate('Metal',1536,-6.63,-5.63,0,480,1,False)
    for j in range(2):
        y=(.5+j)*.15625
        p.rect(-6.202,y,.678,.155,color('847766',16+j*9))
        p.rect(-6.211,y,.665,.136,None,color('292b2b',84),.0026,.009)
        p.line([(-6.517,y+.075),(-5.882,y+.075)],color('e2d8c6',114),.0027)
        p.line([(-6.517,y-.077),(-5.871,y-.077)],color('302a24',174),.0048)
        p.line([(-6.566,y+.072),(-6.531,y+.052),(-6.475,y+.044)],fine,.003)
        p.poly([(-6.583,y-.016),(-6.514,y-.019),(-6.487,y-.012),(-6.487,y+.012),(-6.513,y+.018),(-6.583,y+.016)],color('322c27',162),color('221f1e',145),.002)
        for x in (-6.471,-5.91):
            for s in (-1,1):
                p.dot(x,y+s*.047,.0046,color('312a29',178))
                p.dot(x+.001,y+s*.047-.001,.0023,color('bbb9ac',148))
        p.bolts((-5.856,y-.057),(-5.856,y+.057),4,.0031,warm)
        for _ in range(68):
            r=y+rng.uniform(-.062,.062)
            x0=rng.uniform(-6.55,-6.31);x1=rng.uniform(-6.25,-5.936)
            c='dccfc1'if rng.random()>.47 else '5d4e44'
            p.line([(x0,r),(x1,r+.001)],color(c,rng.randint(6,23)),rng.uniform(.0007,.0029))
    for x,c,w in [(-5.897,'262524',.006),(-5.865,'988c7c',.009),(-5.853,'222626',.004),(-5.842,'c6bdb0',.003),(-5.788,'2f2c29',.003)]:
        p.rect(x,.15625,w,.313,color(c,156))
    p.save()
    p=Plate('Wheels',1536,-.52,.52,-.52,1536,1,False)
    # Low-contrast sidewall ridges leave the broad worn tread independent.
    for rad,c,w in [(.488,'222321',.004),(.459,'181919',.005),(.435,'4f5150',.0036),(.429,'111213',.005),(.411,'55534e',.0026),(.354,'3c403f',.009),(.342,'505153',.0046),(.296,'0b0f11',.011),(.286,'464d51',.0054),(.282,'757777',.0024)]:
        p.dot(0,0,rad,None,color(c,159),w)
    for i in range(40):
        a=math.tau*i/40.
        s,c=math.sin(a),math.cos(a)
        p.line([(.451*c,.451*s),(.456*c,.456*s)],color('7a746d',96),.0052)
    for deg in (31,210):
        a=math.radians(deg)
        p.dot(.376*math.cos(a),.376*math.sin(a),.0085,color('d6bc87',98))
    for rad,c,w in [(.255,'565a59',.004),(.237,'d3d2c5',.004),(.213,'343c40',.013),(.191,'737674',.007),(.158,'c6c8c7',.01),(.147,'454844',.012),(.114,'454744',.009),(.072,'465256',.011),(.061,'d2d6d2',.0056)]:
        p.dot(0,0,rad,None,color(c,172),w)
    for i in range(10):
        a=math.tau*i/10
        s,c=math.sin(a),math.cos(a)
        p.dot(.17*c,.17*s,.0187,color('292f31',197),color('d6d6c8',197),.0025)
        p.dot(.118*c,.118*s,.0106,color('56534d',223),color('363c3c',214),.0031)
        p.dot(.118*c,.118*s,.0059,color('b1b5b2',190))
    p.save()

if __name__=='__main__':
    sides()
    covers()
    vertical()
    planes()
    dorsal()
    running_trim()
    (out/'layout.json').write_text(json.dumps(dict(serial=serial,plates=J),indent=2)+'\n')

