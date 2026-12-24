"""Graphic artwork for the optional tank pair in exterior V9.

Two separate original plates. One modulates the coating and one carries
the stencil colours. Photo shapes are approximated with strokes and dabs.
Do not read text, dimensions or a specific tank version into them.
"""
from math import cos,sin,pi
from pathlib import Path

SIZE=(3072,1664)
BOUNDS=(-3.44,0.,5.58,3.0225)
START=.036
WRAP=2.218
BOTTOM=START+WRAP*.5
WALL=2.858
PATH=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'
TONE='V9-shell.png'
INK='V9-tank-print.png'
KEY='UV_V9Shell'


def atwall(x,side):
    return .893*x+(-.53 if side<0 else 1.916)


def print_dabs(d,x,y,span,n,direction,colour):
    # Source text is unresolved. Keep the envelope and uneven ink density
    # of each short run. Use vertical strokes and worn edges at this scale.
    rng=d.r
    for j in range(n):
        w=span[j] if isinstance(span,list) else span
        xx,end=x-w*.5,x+w*.5
        yy=y+j*direction
        while xx<end-.0009:
            chunk=min(end,xx+rng.uniform(.012,.048))
            while xx<chunk-.0009:
                ink=tuple(round(v*rng.uniform(.72,1.)) for v in colour)
                a=rng.uniform(.0024,.0037)
                b=rng.uniform(.0023,.0039)
                tilt=rng.choice((0.,.0007,.0013,-.0006))
                d.line([(xx,yy-a),(xx+tilt,yy+b)],rng.uniform(.0013,.0026),ink)
                if rng.random()<.79:
                    t=rng.choice([-a,.0,b])
                    d.line([(xx,yy+t),(xx+rng.uniform(.0018,.0048),yy+t)],
                           rng.uniform(.0011,.0022),ink)
                xx+=rng.uniform(.0021,.0055)
            xx=chunk+rng.uniform(.0031,.0087)


def body(a,d):
    # Shared V8 shell. As seen in f20532 the centre of the underside is
    # comparatively clean between the two rows of side arrows.
    for x in (-1.78,.469):
        a.trace([(x,START-.003),(x,START+WRAP+.003)],.0033,88,58,173)
        a.line([(x-.009,START),(x-.009,START+WRAP)],.0036,(155,132,124))
        a.line([(x+.007,START),(x+.007,START+WRAP)],.0019,(185,116,138))
        for j in range(19):
            y=a.r.uniform(START+.025,START+WRAP-.025)
            a.streak(x+.004,y,-a.r.uniform(.046,.196),a.r.uniform(.005,.018),a.r.uniform(2.,9.))
    # Short dotted run across the forward band in 0841 and f20533.
    for j in range(30):
        y=START+WRAP*(j+.21)/30
        a.dot(.459,y,a.r.uniform(.0057,.0079),49,'flush',a.r.random()*pi)
        if j%2==1:a.ellipse(.460,y,.0038,.0039,(66,141,86))
        if j%3==0:
            a.streak(.456,y,-.057,.005,17,.004)
    for side in (-1,1):
        centre=BOTTOM+side*.25*WRAP
        v=lambda h:centre+side*h
        # The centre arrow sits much closer to the aft one in the
        # broadside and in the opposite quarter view.
        for i,x in enumerate((-1.195,-.359,1.249)):
            w=(.061,.061,.062)[i]
            d.poly([(x+s*w*.5,v(t)) for s,t in [
                (-.55,-.114),(.55,-.114),(.55,-.194),(1.,-.194),
                (0.,-.232),(-1.,-.194),(-.55,-.194)]],(0,239,0))
            print_dabs(d,x,v(-.094),.106,1,0.,(0,184,0))
            print_dabs(d,x,v(-.087),.050,1,0.,(0,117,0))
            a.streak(x+.013,v(-.194),-.179,.013,8,-.002)
        # Broken dark block, small red line and two uneven red rows.
        print_dabs(d,.201,v(.138),[.188,.242,.222,.25,.193,.14,.125,.078],
                   8,-.011*side,(0,204,0))
        print_dabs(d,.194,v(.035),[.228,.203],2,-.0076*side,(247,0,0))
        print_dabs(d,-.228,v(.123),[.066,.082],2,-.008*side,(236,0,0))
        for j in range(3):
            print_dabs(d,-.228,v(.094-.022*j),[.284+.015*j,.291+.015*j],
                       2,-.0064*side,(251,0,0))
        print_dabs(d,-1.542,v(-.153),[.090,.081],2,-.009*side,(0,95,0))
        if side>0:
            a.ellipse(.651,v(.368),.102,.054,(142,155,117))
            d.ellipse(.651,v(.368),.089,.046,(233,0,0))
            d.ellipse(.651,v(.368),.024,.015,(97,43,0))
            print_dabs(d,.663,v(.282),[.167,.128],2,-.009*side,(201,0,0))
        a.streak(.396,v(.009),-.44,.031,7,-.001)
        a.streak(.504,v(-.208),-.42,.012,7,-.029)
        a.streak(1.585,v(.016),-.92,.050,-3,-.009)
        a.streak(-1.81,v(-.17),-.51,.017,10,-.004)
        a.streak(-1.779,v(.122),-.64,.044,4,.005)
        a.streak(-.28,v(.365),-1.38,.041,15,.015)
        # A much fainter line only on the curved shoulder near the nose.
        a.line([(1.258,v(.314)),(1.258,v(.08)),(1.258,v(-.038))],.0038,(147,146,110))
        a.streak(1.26,v(.088),-.168,.022,7,.011)
    # Underside. Both visible shells in f20533 carry a pale circular
    # fleck aft of a small dark spot on the same image side.
    x,y=-1.516,BOTTOM+.174
    a.ellipse(x,y,.105,.094,(146,142,108))
    a.ellipse(x,y,.099,.088,(174,118,128))
    a.ellipse(x-.004,y+.004,.045,.042,(118,151,94))
    a.ellipse(x-.004,y+.004,.040,.038,(172,136,127))
    for q in (0,pi*.48,pi,pi*1.56):
        a.dot(x+.078*cos(q),y+.073*sin(q),.005,63,'small')
    a.streak(x-.035,y,-.153,.008,17)
    a.trace([(x-.106,y+.052),(x-.050,y+.084),(x+.052,y+.084),(x+.094,y+.051)],.0028,95,89)
    a.line([(x-.118,y+.104),(x+.112,y+.104)],.005,(87,144,92))
    a.line([(x-.095,y+.117),(x+.019,y+.117)],.0038,(135,159,113))
    for x,y in [(-1.298,BOTTOM-.066),(.742,BOTTOM-.074)]:
        a.streak(x,y,-.17,.025,11,-.001)
        a.ellipse(x,y,.047,.045,(155,143,118))
        a.ellipse(x,y,.041,.041,(178,118,139))
        a.dot(x,y,.015,57,'cup')
        for j in range(4):
            a.dot(x+.032*cos(pi*.5*j),y+.031*sin(pi*.5*j),.0035,71,'small')
    for x in (-1.74,.484):
        a.streak(x,BOTTOM,-.44,.016,7,.004)


def wall_art(a,d):
    # The two larger raised flanks in the photographs have sparse points
    # above a low strip. Coordinates are estimates on the V9 wall.
    for sign in (-1,1):
        u=lambda x:atwall(x,sign)
        v=lambda h:WALL-h
        a.run((u(-2.554),v(.131)),(u(-1.996),v(.049)),9,.004,83,'small',.15)
        a.streak(u(-1.874),v(.113),-.717,.041,18,-.093)
        a.streak(u(-1.899),v(.356),-.905,.015,10,.032)
        a.trace([(u(-1.989),v(.071)),(u(-1.86),v(.168)),(u(-1.86),v(.412))],
                .0025,132,91,179)
        a.trace([(u(-1.923),v(.045)),(u(-1.45),v(.044)),
                 (u(-1.36),v(.077)),(u(-.504),v(.077)),(u(-.385),v(.043)),
                 (u(-.181),v(.043))],.0025,108,84,175)
        a.line([(u(-1.846),v(.384)),(u(-.401),v(.388))],.0032,(147,136,117))
        a.line([(u(-1.816),v(.381)),(u(-.412),v(.385))],.0019,(190,94,138))
        a.run((u(-1.835),v(.366)),(u(-.443),v(.369)),20,.0044,76,'flush',.31)
        a.run((u(-1.814),v(.059)),(u(-1.474),v(.059)),5,.0047,76,'small')
        a.run((u(-.290),v(.313)),(u(-.164),v(.161)),4,.004,89,'small')
        for x in (-1.167,-.667):
            y=v(.153)
            a.hatch(u(x),y,.105,.053,.024,159,127,.0044,136)
            for j in (-1,1):
                a.dot(u(x)+j*.023,y,.0187,46,'head',a.r.random()*pi)
                d.ellipse(u(x)+j*.023,y,.0096,.0096,(0,0,91))
            a.streak(u(x)-.042,y,-.151,.024,16,.004)
        a.line([(u(-.361),v(.327)),(u(-.228),v(.162)),
                (u(-.219),v(.129)),(u(-.218),v(.042))],.0023,(134,144,101))
        print_dabs(d,u(-1.537),v(.221),[.115,.098],2,.011,(0,89,0))
        a.streak(u(-.239),v(.061),-.25,.012,21,-.057)
        a.streak(u(-1.35),v(.142),-.55,.021,8,.0)
        a.streak(u(-.373),v(.391),-1.4,.035,13,.012)
        # Dark interruption in the short reflective strip.
        for j in (-1,1):
            a.line([(u(-.9+j*.22),v(.099)),(u(-.9+j*.22),v(.041))],.003,(69,146,84))
        a.hatch(u(-.901),v(.047),.055,.032,.009,72,101,.0025,134)
        a.box(u(-.901),v(.047),.031,.018,(125,99,160),.008)
        for x in (-1.241,-1.137,-1.02,-.756,-.691,-.588):
            a.dot(u(x),v(.044),.0089,46,'cup')
        a.line([(u(-1.231),v(.070)),(u(-.61),v(.069))],.0038,(218,87,142))
        a.dot(u(-1.886),v(.089),.012,82,'flush',.78)


def draw():
    from surface_art import Sheet,Image
    a=Sheet(BOUNDS,SIZE,9328,scale=2)
    marks=Sheet(BOUNDS,SIZE,9324,scale=2)
    marks.ink.rectangle((0,0,marks.w,marks.h),(0,0,0))
    body(a,marks)
    wall_art(a,marks)
    a.save(PATH/TONE,noise=(2.67,1.55,.44),rough=.91)
    marks.img.resize(SIZE,Image.Resampling.LANCZOS).save(PATH/INK,compress_level=8)
    print(INK,(PATH/INK).stat().st_size)


if __name__=='__main__':draw()
