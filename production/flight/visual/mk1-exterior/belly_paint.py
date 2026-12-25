"""Author the lower face in its closed pose. Visual decisions from f20533
and f17478, the open examples f06408 and 0270. Number shapes are still
the original LA-5097 image. Fine material variation and placement estimated.
"""
from surface_art import Sheet
from pathlib import Path
from math import sin,cos,pi
import sys

def artwork(foot_marks=True):
    d=Sheet((-2.56,-.96,2.56,1.92),(2560,1920),5097)
    # Aft triangular field and the small row of fasteners along its shoulder.
    d.poly([(-2.405,-.508),(-1.704,-.269),(-1.67,-.244),(-1.67,.244),(-1.704,.269),(-2.405,.508)],
           (160,136,128))
    d.trace([(-2.335,-.468),(-2.352,-.361),(-2.352,.355),(-2.337,.47)],.0024,99,84)
    d.trace([(-1.614,-.242),(-1.614,-.088),(-1.637,-.064),(-1.637,.091),(-1.614,.113),(-1.614,.24)],.0022,119,88)
    for s in (-1,1):
        # One continuous joint impression with an integrated, tapering edge.
        # Keep both terminations on the paint itself, clear of the other leaf.
        lap=[(-2.408,.518),(-2.361,.517),(-2.327,.51),(-2.261,.484),
             (-1.835,.316),(-1.789,.299),(-1.716,.281),(-1.69,.273),
             (-1.68,.266),(-1.671,.254),(-1.667,.251)]
        curve=[(x,s*y) for x,y in lap]
        d.line(curve,.014,(190,101,145))
        d.line(curve,.011,(111,145,89))
        d.line(curve,.0073,(36,159,34))
        d.line(curve[1:-2],.0053,(29,159,23))
        for x,y in [curve[0],curve[-1]]:d.ellipse(x,y,.0029,.0029,(49,139,51))
        d.run((-2.32,.478*s),(-1.743,.262*s),10,.0037,67,drop=.0)
        d.run((-2.340,s*.039),(-2.340,s*.414),7,.0035,64)
        d.run((-1.635,s*.125),(-1.635,s*.225),3,.0032,77,drop=0)
        d.run((-1.565,.224*s),(-.939,.224*s),12,.0036,62)
    d.hatch(-2.23,-.207,.137,.104,.012,165,122)
    d.hatch(-2.217,-.057,.138,.130,.009,166,115)
    d.hatch(-2.215,.073,.12,.103,.006,160,129)
    # Blue-grey block and broken tiny light marks. No text has been resolved.
    d.poly([(-2.304,.329),(-2.159,.304),(-2.159,.38),(-2.304,.439)],(119,118,125))
    for k in range(4):
        x=-2.184-k*.009
        for j in range(5):
            if d.r.random()<.22:continue
            y=.323+j*.012
            d.line([(x,y),(x,y+d.r.uniform(.006,.010))],.0035,(205,130,133))
    for k in range(3):
        d.line([(-2.263+.008*k,.344),(-2.263+.008*k,.397)],.0031,(178,128,131))
    d.hatch(-2.052,-.192,.138,.103,.008,164,111)
    d.dot(-2.28,-.135, .014,59,'dome',.7)
    d.dot(-2.219,.046,.016,53,'dome',-.42)
    d.dot(-1.947,-.211,.021,56,'dome',.39)
    # Shadow around the existing movable aperture artwork and adjacent recesses.
    d.hatch(-2.045,.085,.132,.302,.012,123,74,.003,155)
    d.hatch(-1.877,.087,.083,.060,.024,136,80,.002)
    d.box(-1.876,.086,.058,.03,(37,166,50),.014)
    d.line([(-1.869,.070),(-1.863,.099)],.0047,(224,84,148))
    d.hatch(-1.713,.145,.084,.082,.010,150,97)
    d.hatch(-1.713,-.147,.083,.081,.013,163,102)
    for x,y,w in [(-1.925,-.119,.086),(-1.720,.13,.06),(-1.734,-.119,.057)]:
        d.trace([(x,y-.5*w),(x,y+.5*w)],.0021,98,69)
        d.line([(x-.009,y-.2*w),(x-.009,y+.3*w)],.0032,(106,118,116))
    for x,y,w in [(-2.25,-.144,.014),(-2.046,-.079,.021),(-1.728,.052,.014),(-1.805,-.164,.015)]:
        d.line([(x,y),(x+w,y)],.0098,(222,123,135))
    # A faint cross strip just forward of the slots, with a few dissimilar catches.
    d.hatch(-.893,0,.135,.455,.015,163,115,.0021,122)
    d.run((-.946,-.213),(-.946,.214),8,.0041,68,drop=.0)
    d.run((-.841,-.202),(-.841,.213),8,.0041,69,drop=.13)
    d.dot(-.888,.002,.019,58,'dome',-.47)
    d.dot(-.876,.118,.012,62,'cup')
    d.dot(-.88,-.118,.014,42,'cup')
    d.line([(-.909,-.133),(-.887,-.133)],.01,(233,79,145))
    d.run((-.735,-.22),(-.735,.22),7,.0029,91)
    d.trace([(-.63,-.269),(-.382,-.269)],.0021,131)
    # Numbered door fairing feet. The dark clip on each tip is separate data
    # so the apparent joint breaks across the rounded hump in grazing views.
    for s in (-1,1):
        def points(xs):return [(x,s*y)for x,y in xs]
        d.poly(points([(-.742,.309),(-.697,.334),(-.685,.481),(-.713,.645),
                       (-.694,.846),(-.361,.846),(-.373,.311)]),(162,137,128))
        d.trace(points([(-.741,.296),(-.735,.347),(-.70,.369),(-.696,.45),
                        (-.70,.517),(-.724,.641),(-.718,.753),(-.696,.83)]),.0039,72,59)
        d.run((-.744,s*.52),(-.744,s*.726),5,.0037,63,drop=.11)
        d.trace(points([(-1.21,.347),(-1.115,.34),(-.829,.34),(-.777,.349)]),.0015,115,88)
        for x,y,hw,hy in [(-.758,.403,.015,.044),(-.648,.789,.015,.029)]:
            if foot_marks:  # V60 carries the marks only on the raised pieces.
                d.trace(points([(x+.002,y-hy),(x+hw,y-hy*.82),(x+hw,y+hy*.83),(x-.002,y+hy)]),.007,48,37,172)
                d.line(points([(x+hw-.003,y-hy*.6),(x+hw-.003,y+hy*.57)]),.0046,(85,85,135))
                d.dot(x+.009,s*(y-.007),.0085,31,'head',.35)
            else:
                d.r.random()  # Keep later streaks and heads on the same seed.
            d.streak(x,s*y,-.146,.024,24)
            d.streak(x-.025,s*(y+hy),-.185,.006,19)
        d.trace(points([(-1.901,.688),(-1.545,.688),(-1.45,.717),(-1.443,.807)]),.00185,113,82)
        d.run((-2.314,s*.826),(-1.487,s*.827),16,.0036,80)
        d.run((-1.33,s*.826),(-.538,s*.827),14,.0037,76)
        d.run((-1.315,s*.441),(-1.361,s*.784),7,.0034,89)
        d.run((-2.37,s*.556),(-2.37,s*.792),6,.0032,60)
        for x,y in [(-1.746,.49),(-1.657,.59),(-1.507,.779),(-1.363,.282),(-.48,.79),(-.59,.494)]:
            d.dot(x,y*s,.0063,56,'flush',d.r.random()*pi)
        for x,y,a,r,i in [(-1.36,.455,-.245,.104,10),(-1.4,.676,-.245,.108,12),
                          (-2.324,.573,-.13,.043,13),(-.595,.378,-.22,.061,9),
                          (-1.09,.462,-.14,.021,14),(-.733,.688,-.28,.108,9),
                          (-1.453,.734,-.35,.037,14)]:
            d.streak(x,s*y,a,r,i*d.r.uniform(.76,1.13),s*d.r.uniform(-.02,.02))
        # Mixed, short horizontal deposits. Keep an occasional sharp break.
        for _ in range(39):
            x=d.r.uniform(-2.39,-.54);y=d.r.uniform(.27,.81)
            d.streak(x,s*y,-d.r.uniform(.026,.19),d.r.uniform(.0013,.009),
                     d.r.uniform(-6,15),d.r.uniform(-.007,.007))
    for x in (-1.385,-1.294,-1.204,-1.111):
        d.streak(x,.009,-.095,.154,13)
        d.trace([(x,-.119),(x,.113)],.027,68,29,165)
        for y in [-.111,.106]:
            d.streak(x+.009,y,-.125,.015,9)
    for x,y,l,r,i in [(-2.003,.183,-.245,.062,22),(-2.06,-.018,-.296,.043,18),
                      (-1.885,.104,-.165,.028,24),(-1.669,-.159,-.252,.052,19),
                      (-.89,.004,-.165,.044,13),(-1.693,.155,-.144,.071,18)]:
        d.streak(x,y,l,r,i)
    return d

if __name__=='__main__':
    root=Path(__file__).resolve().parents[4]
    out=root/'.research'/'mk1-exterior'/'art'/'keel.png'
    artwork().save(out)
