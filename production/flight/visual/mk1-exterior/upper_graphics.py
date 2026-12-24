"""V15 • Root rule and round marks, upper wings only.

Original masks for the generic LA-5097 game livery. Read the jog in
the LA-5018 bank and the spacing in both display passes. The fine boxes
stand in for unresolved lettering. No technical values are inferred.
"""
from pathlib import Path
from math import tau,cos,sin
from upper_field import ATLAS,RULE

INK='V15-wing-register.png'
PANEL='V15-wing-detail.png'
SIZE=(4096,2048)
RED=(-.410,1.548)
PALE=(-1.762,1.737)
COVERS=(
   (.071,1.345,.053,11),
   (-1.498,1.717,.0465,11),
   (*PALE,.077,14),
   (-2.228,2.357,.054,11),
   (-3.149,1.828,.083,16))

def stroke2(draw,mid,side,scale):
    # A cropped form with flat foot, slight overhang and rounded shoulder.
    xp,yp=mid
    p=[(-.50,-.074),(-.50,-.279),(-.40,-.436),(-.20,-.509),
       (.136,-.509),(.328,-.444),(.431,-.302),(.427,-.123),
       (.34,-.010),(-.145,.267),(.261,.267),(.261,.20),
       (.477,.20),(.477,.478),(-.498,.478),(-.498,.277),
       (-.376,.16),(.073,-.111),(.13,-.185),(.079,-.285),
       (-.07,-.311),(-.181,-.26),(-.19,-.074)]
    draw.poly([(xp-side*x*scale*.80,yp+scale*(y-side*x*.031))for x,y in p],224)

def packet(side):
    from surface_art import Sheet
    from PIL import Image
    a=Sheet(ATLAS,SIZE,1231,2)
    # Each layer is independent, so the suppression of old graphics can
    # also overlap a new mark without losing either colour.
    def mono():
        from PIL import ImageDraw
        a.img=Image.new('L',(a.w,a.h))
        a.ink=ImageDraw.Draw(a.img)
    def result():
        return a.img.resize(SIZE,Image.Resampling.LANCZOS)
    mono()
    # Projected positions on the V14 wing. Suppress only the old rule,
    # nearby indistinct print, upper forward disc and the small numbers.
    a.poly([(-4.075,1.078),(-2.529,1.104),(1.223,1.212),(1.238,1.367),
            (-1.2,1.348),(-4.075,1.257)],255)
    for x,y,rx,ry in ((.223,1.712,.076,.073),(-.052,1.623,.056,.051),
        (-2.973,1.573,.244,.056),(-2.582,.886,.095,.060),
        (-3.003,2.964,.164,.058)):
        a.ellipse(x,y,rx,ry,255)
    # Do not let legacy panel outlines cross the cover artwork.
    for x,y,r,_ in COVERS:
        a.ellipse(x,y,r,r,255)
    a.ellipse(*RED,.060,.060,255)
    erase=result()
    mono()
    a.line(RULE,.0095,178)
    a.line(RULE,.0056,216)
    # Let a few short interruptions reveal the light seam below.
    for x,y in ((1.463,1.232),(-.32,1.169),(-2.462,1.096)):
        a.line([(x-.003,y-.004),(x,y+.004)],.0022,125)
    x,y=RED
    for r,value in ((.060,106),(.0568,231),(.0416,202),(.038,227),
                    (.019,91),(.0135,136),(.0115,0)):
        a.ellipse(x,y,r,r,value)
    for j in range(6):
        phi=j*tau/6.+.15
        a.ellipse(x+.045*cos(phi),y+.045*sin(phi),.0029,.0029,69)
    a.line([(x+.035,y-.006),(x+.011,y-.003)],.0028,119)
    a.ellipse(x+.035,y,.0041,.0041,69)
    red=result()
    mono()
    for x,y,h in ((-.071,1.245,.073),(-3.578,.983,.064),(-2.981,2.79,.072)):
        stroke2(a,(x,y),side,h*.959)
    # Isolated warning dots just aft of the brighter bevel.
    for x,y,w in ((.269,1.738,.019),(.292,1.734,.006),(-.28,1.999,.020),
                  (-2.624,3.387,.011),(-3.54,3.893,.016)):
        a.line([(x,y),(x-w,y+w*.3)],.004,148)
    return Image.merge('RGB',(red,result(),erase))

def oval(a,x,y,r,count):
    # Two narrow broken perimeters and individual recessed points.
    for k,col in ((1.053,(189,100,156)),(1.,(108,157,74)),(.955,(160,131,131)),(.874,(170,116,128))):
        a.ellipse(x,y,k*r,k*r,col)
    for j in range(count):
        p=(j+.61)*tau/count
        a.dot(x+r*.913*cos(p),y+r*.913*sin(p),.0037,58,'cup')
    # Low contrast blocks seen immediately inboard of the covers.
    if r<.08:
        for i in range(2):
            for j in range(5):
                xx=x-.032+.014*j
                a.box(xx,y-r-.032+i*.006,.0105 if j!=4 else .006,.004,
                      (114,143,127))

def covers():
    from surface_art import Sheet
    from PIL import Image
    a=Sheet(ATLAS,SIZE,898,2)
    # Body-side edges on either side of the red rule. Subdued, uneven
    # coverage follows the visible row spacing, not a claimed exact count.
    a.trace([(1.635,1.12),(.931,1.123),(.405,1.071),(.042,1.053),
             (-.742,1.013),(-1.824,.965),(-2.939,.951),(-3.64,.932)],
             .0019,116,69,175)
    a.trace([(.593,1.189),(.58,1.055),(.574,.94)],.0025,106,66,181)
    for x in (.08,-.557,-2.209,-2.68):
        y=1.182+.034*x
        a.trace([(x-.025,y-.185),(x-.005,y-.035),(x+.006,y-.007)],
                .002,113,78,178)
    for p,q,n in [((1.591,1.134),(.55,1.109),23),
                  ((.495,1.094),(-.548,1.044),24),
                  ((.488,1.155),(-.531,1.113),25),
                  ((-.61,1.043),(-1.965,.985),30),
                  ((-2.258,.978),(-3.554,.951),32),
                  ((-.030,1.15),(-.037,1.010),5),
                  ((-2.237,1.071),(-2.252,.932),5)]:
        a.run(p,q,n,.00305,77,'cup',.12)
    for x,y,length in [(-.812,1.318,.373),(-1.256,1.305,.361),(-2.438,1.25,.425),
                       (-3.097,1.234,.477)]:
        x0=x-length*.5;x1=x+length*.5
        a.trace([(x0-.001,y-.153),(x0-.008,y-.014),(x0,y),(x1,y+.015),
                 (x1+.013,y+.007),(x1+.018,y-.126)],.00165,126,86,175)
        a.run((x0+.022,y-.012),(x1-.008,y+.002),10,.0028,70,'cup',.15)
        for xx in (x0+.011,x1-.006):
            a.run((xx,y-.038),(xx+.004,y-.113),3,.0026,82,'cup',.15)
    for info in COVERS:oval(a,*info)
    x,y=RED
    for radius,tone in ((.062,(177,96,148)),(.058,(122,146,78)),
            (.053,(145,112,118)),(.044,(171,103,141)),
            (.021,(96,159,103)),(.012,(83,121,87))):
        a.ellipse(x,y,radius,radius,tone)
    # Frame and abstract bars. The reference text is too small to read.
    a.hatch(x,y-.123,.136,.057,.004,152,66,.0031)
    for k,width in enumerate((.076,.057,.082,.038)):
        a.box(x-.018,y-.141+.011*k,width,.0042,(69,134,127))
    a.box(x+.038,y-.122,.0037,.05,(84,135,122))
    a.poly([(x+.046,y-.144),(x+.063,y-.112),(x+.046,y-.105)],(66,134,128))
    for j in range(6):a.box(x-.034+.014*j,y-.081,.010,.006,(67,127,125))
    # Local staining around the base of the raised dot above the disc.
    a.ellipse(x+.051,y-.134,.013,.013,(91,148,101))
    # Occasional contrasting points visible along the swept edge.
    for x0,y0 in ((.263,1.739),(-.309,1.991),(-2.583,3.377),(-3.544,3.889)):
        a.run((x0,y0),(x0-.066,y0+.018),3,.0034,57,'dome',.10)
    # Wear remains local, with only a few pinpoints picking up
    # direct light. Do not outline the entire panel.
    for x,y,r,n in COVERS:
        for i in range(34):
            angle=a.r.random()*tau
            w=a.r.uniform(.001,.0024)
            a.ellipse(x+r*1.025*cos(angle),y+r*1.025*sin(angle),w*1.45,w,
                      a.r.choice(((92,115,94),(191,92,161),(171,107,133))))
    for x,y,length in ((.592,1.097,.058),(-2.352,1.156,.027),(-.647,1.083,.057),(-1.031,1.118,.035)):
        a.line([(x,y),(x-length,y-.002)],.0027,(139,140,112))
    return a.img.resize(SIZE,Image.Resampling.LANCZOS)

def artwork():
    from PIL import Image
    store=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
    store.mkdir(parents=True,exist_ok=True)
    im=Image.new('RGB',(SIZE[0],2*SIZE[1]))
    for j,side in enumerate((1,-1)):im.paste(packet(side),(0,j*SIZE[1]))
    for img,name in ((im,INK),(covers(),PANEL)):
        img.save(store/name,compress_level=6)
        print(name,img.size,(store/name).stat().st_size)

if __name__=='__main__':
    artwork()
