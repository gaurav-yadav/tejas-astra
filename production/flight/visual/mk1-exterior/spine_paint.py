"""V29. Original spine artwork in the 40-point sections of V28.

x runs forward. Rows on top of the sheet are port. One contour interval
maps to .05 on the sheet. The tabulated edge follows the *model* where
the spine disappears under the shoulder. Camera comparisons constrain
the main joins and port wedge. All finer patterns are estimates.
"""
import sys
from math import cos,sin,tau
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter

from surface_art import Sheet

BOUNDS=(-3.305,-.625,5.,1.25)
SIZE=(4096,1024)
EDGE=((-3.242,10.77),(-3.084,11.08),(-2.943,11.26),(-2.812,11.40),
      (-2.674,11.31),(-2.534,11.02),(-2.305,10.41),(-2.092,10.15),
      (-1.991,10.11),(-1.620,10.05),(-1.040,9.86),(-.460,9.31),
      (.120,7.80),(.700,7.17),(.910,7.31),(1.130,7.58),(1.360,7.94))


def lower(x):
    xp,yp=zip(*EDGE)
    return float(np.interp(x,xp,yp))*.05


def grounds(s):
    # Very slight panel changes. The long narrow light catches on the
    # real upper shell are specular, so vary sheen more than pigment.
    for side in (-1.,1.):
        def curve(u,v):
            return [(x,side*(lower(x)-v)) for x in np.linspace(*u,18)]
        for a,b,r,g in [
                (-3.23,-2.41,166,125),(-2.41,-1.98,164,131),
                (-1.98,-1.078,168,122),(-1.078,.272,166,128),(.272,.678,167,135)]:
            pts=curve((a,b),-.025)+[(b,.129*side),(a,.129*side)]
            s.poly(pts,(round(r+s.r.uniform(-.93,.93)),g,128))
        s.poly(curve((-3.21,.732),-.009)+curve((.732,-3.21),.025),(156,142,128))
        s.poly(curve((-2.6,.54),.019)+curve((.54,-2.6),.049),(165,134,128))
    s.box(-.842,0.,2.182,.244,(170,122,128),.026)
    s.img=s.img.filter(ImageFilter.GaussianBlur(s.p*.012))
    s.ink=ImageDraw.Draw(s.img)
    for x,a,l,w,strength in [(-1.026,.112,-.42,.026,9),(-.231,-.068,-.22,.037,11),
                    (-2.458,.145,-.521,.075,8),(-2.455,-.138,-.374,.045,5),
                    (-2.093,-.421,-.379,.043,8),(-1.408,.394,-.488,.016,6),
                    (.271,-.106,-.512,.018,7),(-1.98,-.173,-.176,.016,9),
                    (-.121,.293,-.391,.022,6),(-1.704,-.031,-.145,.018,11)]:
        s.streak(x,a,l,w,strength,-.009)
    for i in range(55):
        v=s.r.uniform(-.36,.36)
        s.streak(s.r.uniform(-2.72,.363),v,-s.r.uniform(.07,.348),s.r.uniform(.001,.009),
                 s.r.uniform(-5,8),s.r.uniform(-.009,.009))


def rivet(s,x,y,r=.0046,bright=False):
    u=s.r.random()
    if bright or u>.911:
        s.dot(x,y,r*1.105,83,'flush',s.r.random()*tau)
        s.ellipse(x,y,.61*r,.58*r,(218,72,156))
    elif u>.77:
        s.dot(x,y,r*1.02,64,'cup')
    else:
        s.dot(x,y,r,s.r.randint(42,80),'small')
    if s.r.random()<.146:
        s.streak(x-.003,y,-s.r.uniform(.039,.131),.0028,
                 s.r.uniform(5.,15.),s.r.uniform(-.002,.002))


def transverse(s):
    # f02530 shows a join near the blade, one behind the cap and a pair
    # of short adjacent runs close to the dark opening. The light is
    # too strong there to establish each fastener.
    for x,weight,dark in [(-3.232,.0046,87),(-2.404,.0031,101),(-1.996,.0029,112),
                            (-1.066,.0035,98),(.286,.0037,94)]:
        s.trace([(x,-.58),(x,0),(x,.58)],weight,dark,79,175)
        for sign in (-1,1):
            end=lower(x)-.011
            n=8 if x<-2.17 else 6
            for i in range(n):
                u=.036+(end-.047)*i/(n-1)
                if u<.102 and abs(x+2.404)<.01:continue
                r=.0047 if x>-2.36 else .0051
                rivet(s,x+.0173,sign*u,r,sign>0 and i==n-1)
                if x==-2.404 and i in (1,2,3,6):
                    rivet(s,x-.018,sign*(u-.007),.0049)
            s.streak(x-.006,sign*.292,-.047,.147,8,sign*.004)


def flanks(s):
    for sign in (-1,1):
        # The broken lower run on 5017 and 5022 follows the visible
        # edge of the fairing. Allow the row to roll down with the hump.
        pts=[(x,sign*(lower(x)-.008))for x in np.linspace(-3.222,.691,116)]
        s.line(pts,.0048,(157,134,114))
        s.line(pts,.0025,(128,142,91))
        for x,v,n in [(-3.166,-2.471,15),(-2.328,-2.043,6),(-1.951,-1.122,15),
                      (-1.011,.236,21),(.348,.65,6)]:
            for i,xx in enumerate(np.linspace(x,v,n)):
                if i%9==6 and x>-2.36:continue
                rivet(s,xx,sign*(lower(xx)-.029+s.r.uniform(-.0009,.0009)),
                      s.r.uniform(.0045,.0058), (i in (5,12,14) and sign>0))
        pts=[(.284,sign*.125),(-1.067,sign*.121),(-1.996,sign*.125),
             (-2.22,sign*.135),(-2.404,sign*.172)]
        # The upper seam fades under the blade foot at a shallow angle.
        s.trace(pts,.0032,97,78,179)
        for x,v,n in [(-2.37,-2.032,8),(-1.962,-1.11,14),(-1.016,.242,19)]:
            for i,xx in enumerate(np.linspace(x,v,n)):
                if i in (5,11) and n>11 and sign>0:continue
                yy=np.interp(xx,*zip(*reversed(pts))) - sign*(.020 if xx>-2.02 else -.019)
                rivet(s,xx,yy,s.r.uniform(.0045,.0058),i%9==0)
        for x,y,r in ((-.219,.055,.009),(1.196,.04,.014),(.418,.03,.007)):
            s.streak(x,sign*y,-.166,r,12)
        s.run((-3.213,sign*.178),(-2.71,sign*.191),9,.0046,61,drop=.21)
        for xx,dd in [(-.756,.198),(-2.56,.281),(-1.903,.405)]:
            s.line([(xx,sign*dd),(xx-.008,sign*(dd+.002)),(xx-.022,sign*dd)],.0018,(198,112,133))


def wedge(s):
    # A little polish at the raised rim of the port mark, then a darker
    # shade of the same coat down the slope. The geometry supplies the
    # contact shadows and short hooked end at an oblique angle.
    run=[(.172,.24,.246),(.15,.239,.246),(.126,.238,.248),(.096,.236,.25),
         (.065,.229,.256),(.032,.220,.263),(.009,.214,.270),(-.01,.21,.276),
         (-.027,.207,.279)]
    s.line([(x,-v+.0028) for x,v,w in run[2:]],.0031,(189,101,137))
    for j,((x,lo,hi),(u,a,b))in enumerate(zip(run,run[1:])):
        def edges(t):
            v=x+(u-x)*t
            return (v,-lo-(a-lo)*t-.001),(v,-hi-(b-hi)*t+.001)
        for i in range(13):
            v=(j+i/13)/8
            s.poly([*edges(i/13),*reversed(edges((i+1)/13))],
                   (int(131-92*v),int(136+19*v),128))
    s.poly([(-.027,-.207),(-.027,-.279),(-.032,-.273),
            (-.045,-.215),(-.045,-.209)],(47,155,128))
    s.streak(-.045,-.256,-.207,.017,7)
    s.streak(-.045,-.276,-.446,.007,8,-.0031)


def artwork(folder):
    s=Sheet(BOUNDS,SIZE,29271)
    grounds(s);transverse(s);flanks(s);wedge(s)
    s.save(folder/'V29-spine.png',noise=(3.71,2.15,1.26),rough=1.23)


if __name__=='__main__':
    artwork(Path(sys.argv[1]))
