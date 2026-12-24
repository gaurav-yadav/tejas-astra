"""V17 • Lower wing line, registration mask and shallow marks.

Derived visually from f20533 (14:16.40), AP Dubai and the LA-5020
bank. Numbers below are illustration coordinates on the V16 game mesh.
The crease on the model sits farther outboard than in the two closest
views. The thin red rule follows the visible skin on this model.
"""
from math import hypot
from pathlib import Path

INK='V17-lower-marks.png'
PANEL='V17-lower-covers.png'
SIZE=(4096,2048)
AREA=(-4.16,.675,6.96,3.48)
DISC=(-3.588,3.117)
OLD=(774.5/4096,1-2479.5/4096)
RING=.185
# Controls follow the exposed V16 shoulder at frame 337, sampled from
# the lower mesh. Allow a narrow gap so the line clears the curved join.
RULE=((-3.94,0.8313),(-3.54,0.878),(-3.14,0.9212),(-2.74,0.9614),(-2.34,0.9985),
      (-1.94,1.0294),(-1.54,1.0516),(-1.34,1.0594),(-1.22,1.0723),(-1.14,1.0872),
      (-0.94,1.1242),(-0.74,1.1604),(-0.54,1.1939),(-0.34,1.2243),(-0.14,1.2506),
      (0.06,1.2723),(0.26,1.2869),(0.46,1.2953),(0.66,1.2992),(0.78,1.2943),
      (0.86,1.2908),(1.06,1.2594),(1.26,1.2154),(1.46,1.1645),(1.66,1.1258),
      (1.76,1.1151),(1.84,1.1105),(2.08,1.106),)
# The oblique outline is clear on the closer wing in f20533.
LID=((-3.054,3.263),(-2.951,3.437),(-2.682,3.313),(-2.78,3.141))
BRIDGE=((-3.808,2.238),(-3.32,1.564))


def markings():
    from surface_art import Sheet
    from PIL import Image,ImageDraw
    a=Sheet(AREA,SIZE,17031,2)
    def mono():
        a.img=Image.new('L',(a.w,a.h))
        a.ink=ImageDraw.Draw(a.img)
    def finish():
        return a.img.resize(a.size,Image.Resampling.LANCZOS)
    mono()
    # All the old lower roundel is covered, including the portion that
    # now falls behind the new one. Only the new sample bypasses this mask.
    a.ellipse(-3.652,3.339,.191,.193,255)
    # Clear the crossing by the lamp. Keep the original V04 lettering
    # to its inboard side. The new continuous return connects at the lip.
    a.poly([(-4.005,3.702),(-3.58,3.651),(-3.084,3.555),(-2.772,3.474),
            (-2.821,3.843),(-3.45,4.127),(-4.08,4.13)],255)
    a.poly(LID,255)
    # Reveal the continuous rear line except directly under the two
    # small accents. Give their masks the same return as the pressed edge.
    for y in (2.177,2.08):
        a.box(-3.919,y,.056,.031,255,.009)
    a.box(-3.9,2.24,.049,.073,255,.008)
    erase=finish()
    mono()
    # A narrow, slightly worn line that continues into the leading face.
    a.line(RULE,.0108,99)
    a.line(RULE,.0069,145)
    for (x,y),(x2,y2) in zip(RULE,RULE[1:]):
        for _ in range(max(1,int((x2-x)*31))):
            t=a.r.random()
            u=x+t*(x2-x)
            v=y+t*(y2-y)+a.r.uniform(-.004,.004)
            a.line([(u,v),(u+a.r.uniform(.001,.006),v)],.0015,a.r.randint(47,124))
    red=finish()
    mono()
    # The yellow flecks read as a broken patch and a short bar.
    # No definitive number is legible at this magnification.
    for x,y in BRIDGE:
        a.poly([(x-.018,y-.038),(x+.024,y-.033),(x+.021,y+.032),
                (x-.018,y+.030)],78)
        a.line([(x-.009,y+.026),(x+.013,y+.024),(x+.012,y-.013),
                (x-.004,y-.016)],.0107,228)
        a.line([(x-.012,y-.027),(x+.012,y-.026)],.009,202)
        for _ in range(17):
            a.ellipse(x+a.r.uniform(-.015,.015),y+a.r.uniform(-.028,.028),.0016,.001,65)
    return Image.merge('RGB',(red,finish(),erase))


def details():
    from surface_art import Sheet
    from PIL import Image
    a=Sheet(AREA,SIZE,17126,2)
    # Short panel at the underside of the outer strip. The photo shows
    # two parallel dark ends and a paler middle under a moving shadow.
    q=LID
    a.poly(q,(160,134,124))
    for i in range(4):
        p,r=q[i],q[(i+1)%4]
        a.trace([p,r],.0061 if i%2==0 else .0033,59 if i%2==0 else 104,63,181)
        x,y=p
        for t in ((.13,.87)if i%2==0 else(.12,.38,.62,.88)):
            a.dot(x*(1-t)+t*r[0]+(-2.88-x)*.068,
                  y*(1-t)+t*r[1]+(3.28-y)*.062,.0048,78,'cup')
    # Connect the original terminal row of heads next to the lamp to
    # the angled tip seam. The short end of the strip stays unchanged.
    a.trace([(-3.910,3.686),(-3.913,3.701),(-3.967,3.740),
             (-3.968,3.855),(-3.947,3.878),
             (-3.889,3.882),(-3.846,3.862),(-3.438,3.841),
             (-3.404,3.820),(-3.385,3.794)],.00285,104,77,180)
    a.box(-3.962,3.775,.042,.016,(211,91,141),.0018)
    a.box(-3.966,3.775,.014,.016,(127,155,114),.001)
    a.dot(-3.966,3.775,.0049,76,'cup')
    for x,y in ((-3.928,3.869),(-3.953,3.817),(-3.893,3.869),(-3.787,3.846),
                (-3.629,3.838),(-3.468,3.83)):
        a.dot(x,y,.0046,79,'cup')
    # Dark interruptions and isolated light catches beside the rear
    # break rather than a continuous dashed trim.
    for x,y in ((-3.915,3.424),(-3.920,2.177),(-3.920,2.08),
                (-3.925,1.262),(-3.917,.943)):
        a.box(x+.001,y,.058,.032,(95,163,85),.009)
        a.box(x+.001,y,.051,.028,(190,95,142),.007)
        a.ellipse(x-.007,y,.016,.012,(238,78,160))
        a.ellipse(x-.007,y,.011,.009,(242,66,176))
        a.dot(x+.015,y,.008,51,'head')
        a.box(x-.042,y,.021,.026,(69,161,71),.004)
        a.ellipse(x-.044,y,.007,.009,(43,174,59))
    a.hatch(-3.9,2.24,.046,.071,.006,184,89,.0028,116)
    for y in (2.218,2.261):
        a.dot(-3.905,y,.006,72,'head')
    # Intermittent marks along the crease. Preserve the clean lower field.
    for (x,y),(u,v) in zip(RULE,RULE[1:]):
        q,r=(x,y+.027),(u,v+.027)
        a.trace([q,r],.0017,130,98,172)
        if x<.45 and u-x>.115:
            a.run((x+.025,y+.039),(u-.024,v+.039),max(2,round(hypot(x-u,y-v)/.073)),
                  .0034,83,'cup',.14)
    for x,y in BRIDGE:
        for j,w in enumerate((.035,.021,.026)):
            a.line([(x+.069,y+.026-.009*j),(x+.069+w,y+.026-.009*j)],
                   .004,(101+j*14,137,126))
    return a.img.resize(SIZE,Image.Resampling.LANCZOS)


if __name__=='__main__':
    root=Path('.research/mk1-exterior/art')
    root.mkdir(parents=True,exist_ok=True)
    for name,make in ((INK,markings),(PANEL,details)):
        img=make()
        img.save(root/name,compress_level=5)
        print(name,img.size)
