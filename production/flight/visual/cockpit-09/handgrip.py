"""C09 single-seat moving handgrip. V81 model mm, visual study only."""
from math import sin, cos, copysign, tau


def _curve(value, exponent):
    return copysign(abs(value)**exponent, value)


def _loft(part, stations, material, count=40):
    """Station = height, centre x/y, half widths, roundness, two edge rises."""
    rings = []
    for height, x, y, a, b, power, rise, roll in stations:
        ring = []
        for i in range(count):
            angle = tau*i/count
            u = _curve(cos(angle), power)
            v = _curve(sin(angle), power)
            ring.append((x+a*u, y+b*v, height+rise*u+roll*v))
        rings.append(ring)
    part.rows(rings, material)


def _band(part):
    collar = part.space(lambda x,y,h: (3273+.937*x-.35*h, y, 2231+.35*x+.937*h))
    collar.turn(0,0,[(-3,20),(-2.4,21.9),(-1,22.45),(3,22.15),
                     (5.7,21.85),(6.4,21.3),(6.8,20)], 'rubber', n=36)
    collar.turn(0,0,[(-1.6,21.95),(-1.3,22.7),(-.9,22.93),(.85,22.85),
                     (1.2,22.56),(1.35,22)], 'oxide', n=36)
    collar.turn(0,0,[(2,21.9),(2.25,22.52),(2.85,22.5),(3.15,21.8)],
                'gasket', n=36)


def _handle(part):
    # Heel flare fades into a narrow waist, then turns under the broad head.
    _loft(part, [
        (2229,3272,0,16.8,17,1,0,0),
        (2236,3270,0,18.5,18,1,.4,0),
        (2239,3265,0,23,23,.92,1,-.2),
        (2241,3263,-1,24,25,.88,1,-.4),
        (2243,3260,-2,25,27,.86,1.5,-.6),
        (2246,3257,-2,25,28,.84,1.7,-.8),
        (2248,3256,-2,23.7,27.5,.84,1.5,-.8),
        (2251,3255,-1.8,22,25.4,.86,1.4,-.7),
        (2256,3254,-1,20.2,22.4,.9,1.4,-.5),
        (2262,3252,-.8,18.4,18.8,.93,1.2,-.4),
        (2269,3249,-.7,17,16.6,.94,1.2,-.4),
        (2276,3246,-.4,16.4,15.8,.92,1.6,-.6),
        (2283,3243,0,16.3,15.9,.89,2.1,-1),
        (2290,3241,0,16.1,16.2,.85,2.6,-1.7),
        (2296,3239,0,16.4,17,.84,3,-2.2),
        (2303,3236,1,18,18.3,.83,3,-2.8),
        (2312,3235,2,19,20,.8,3,-3),
        (2319,3235,2,18.5,19.5,.8,3,-3)], 'palm')
    _loft(part, [
        (2241,3263,-1,23,24,.88,1,-.4),
        (2242,3261.5,-1.5,25.4,26.6,.87,1.25,-.5),
        (2243.3,3260,-2,25.7,27.8,.86,1.5,-.6),
        (2244,3259,-2,24.7,27.2,.85,1.6,-.7)], 'rubber')


def _face(part):
    # Viewed across the seat U runs to the pilot's right. H runs aft.
    return part.space(lambda u,v,h: (3226+.232*v-.973*h, -u, 2324+.973*v+.232*h))


def _outline(points, steps=4):
    """Cyclic cubic rim. The break on the low side stays close to the housing."""
    for i in range(len(points)):
        a,b,c,d = (points[(i+j)%len(points)] for j in (-1,0,1,2))
        for j in range(steps):
            t = j/steps
            yield tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(-p+3*q-3*r+s)*t**3)
                        for p,q,r,s in zip(a,b,c,d))


def _shell(part):
    face = _face(part)
    edge = list(_outline([
        (-40,-9),(-39,0),(-32,7),(-17,14),(-6,18),(5,19),(18,18.5),
        (31,15),(37,11),(38,4),(35,-6),(28,-16),(17,-20),(1,-21),
        (-15,-22),(-28,-21),(-36,-17)]))
    def mould(stations,shade):
        rows = []
        for h,a,b,u,v,drop in stations:
            rows.append([(a*x+u,b*y+v,h+drop*(x/40)**2) for x,y in edge])
        face.rows(rows,shade)
    # Pull the underside in sharply under the overhanging top, then roll
    # a small lip over the recessed front plate.
    mould([
        (-29,.35,.48,-1,1,0),(-28,.5,.6,-1,1.2,0),(-26,.67,.74,0,1.4,0),
        (-22,.80,.85,0,1.7,-.75),(-17,.89,.92,.3,1.6,-1.4),
        (-11,.945,.97,.4,1,-2),(-3,.988,.994,.36,.57,-2.25),
        (5,1.,1.,0,.25,-2.4),(16,1.,1.,0,0,-2.3),
        (18,.998,.998,0,0,-2.2),(19.1,.987,.982,0,0,-2.1),
        (19.6,.964,.947,0,0,-2),(19.7,.919,.88,0,0,-1.9),
        (19.55,.904,.856,0,0,-1.87),(19.12,.901,.85,0,0,-1.86),
        (18.9,.891,.835,0,0,-1.82),(19,.82,.79,0,0,-1.65),
        (19,.64,.68,0,0,-1),(18.9,.37,.42,0,0,-.22),(18.9,.31,.36,0,0,0),
    ],'cap')
    shape = part.shape
    start = shape.solids[-1][2]+1
    for band in range(12,19):
        for i in range(len(edge)):
            shape.patches[start+band*len(edge)+i] = ('gasket' if band==13 else 'black',None)
    shape.patches[-1] = ('black',None)


def _crown(part):
    # The blue strip sits under a thin metal hood. Broken highlights on the
    # knurled edge and top plate take the place of the old button on a box.
    face = _face(part)
    cap = face.space(lambda u,v,h: (u+25.6,v+10.9-.14*u,h))
    cap.box(0,0,19.05,16.6,13.8,4.5,'gasket',r=2.1,b=.83,n=4)
    cap.box(.2,0,21.1,13.6,11.8,1.3,'blue',r=1.85,b=.5,n=5)
    cap.box(.35,1.7,22.1,11.9,8.6,2.6,'black',r=1.8,b=.68,n=4)
    # The top bridge slopes down to meet the frontal insert.
    top = part.space(lambda x,y,z: (3222+x,-25.6+y,2340.8+z+.14*y-.115*x))
    top.box(1,0,-1.35,25,16,5.7,'black',r=2.8,b=.8,n=4)
    top.box(1,0,1.65,24.6,15.6,1.35,'gunmetal',r=2.28,b=.48,n=4)
    top.box(.8,0,2.32,19.4,13.4,.89,'oxide',r=1.74,b=.37,n=4)
    top.disc(6.8,0,2.8,1.93,.7,'steel',n=20,b=.22,tile='slot')
    # Shallow runner and a satin edge, sitting proud of the inset.
    cap.box(-.15,2.32,23.25,13,6.72,2.1,'gunmetal',r=1.32,b=.74,n=4)
    for i in range(5):
        cap.box(-.15,.10+i*1.13,24.29,11.86-abs(i-2)*.3,.7,.77,'steel',
                r=.31,b=.24,n=2)
    cap.box(9.12,1.46,18.37,1.85,10,6.8,'graphite',r=.85,b=.47,n=3)
    # Two small flush top heads. Positions are visual estimates.
    plate = part.space(lambda x,y,h:(3224+x,-11+y,2344.20+h+.029*y-.209*x))
    for x,y in ((1,-.5),(10,.45)):
        plate.disc(x,y,-.56,1.83,1.64,'black',n=16,b=.26)
        plate.disc(x,y,.20,1.22,.48,'steel',n=16,b=.17,tile='slot')


def _pad(face):
    # Four soft corners and shallow concentric flutes visible in the photo.
    pad = face.space(lambda u,v,h: (u+5.1+.053*v,v-.052*u,h))
    _loft(pad, [
        (17.46,0,0,16.3,17,.72,.24,.5),
        (18.8,0,0,17.5,18,.71,.18,.36),
        (19.7,0,0,17.45,17.92,.7,.16,.31),
        (20.3,0,0,17.1,17.3,.68,.1,.21),
        (20.55,0,0,16.5,16.65,.67,0,0)], 'oxide',40)
    _loft(pad, [
        (20.16,0,0,16,16.5,.685,0,0),(20.35,0,0,16.3,16.57,.68,0,0),
        (21.14,0,0,16.27,16.36,.69,0,0),(22,0,0,15.98,16.1,.68,0,0),
        (23,.1,0,15,15.2,.67,0,0),(23.9,.1,0,13.7,14.1,.65,0,0),
        (24.15,.1,0,12.4,12.8,.61,0,0),(24.17,.1,0,11.9,12.35,.59,0,0),
    ],'palm',48)
    rings = []
    for i in range(5):
        r = 11.9-1.74*i
        h = 24.085+.124*i
        for offset,lift in ((0.,-.09),(.21,.073),(.49,.184),(.87,.143),(1.10,0.),(1.37,-.049)):
            rings.append((h+lift,.1,0.,r-offset,r+.39-offset,.54,0,0))
    rings.extend([(24.76,.1,0,3.7,3.9,.61,0,0),(24.9,.1,0,2.7,2.8,.71,0,0)])
    _loft(pad,rings,'oxide',36)
    pad.disc(.1,0,24.98,2.19,1.08,'gunmetal',n=24,b=.45)
    pad.disc(.1,0,25.33,1.83,.9,'steel',n=24,b=.41,tile='fastener')


def _thumb(face):
    _pad(face)
    tip = face.space(lambda u,v,h: (u-24.3,v-8.84,h))
    tip.turn(0,0,[(15,11.05),(17.1,11.8),(18.4,11.9),(19.45,11.45),
                  (19.9,10.6),(20,9.3)],'oxide',n=32)
    tip.turn(0,0,[(18.9,9.9),(20.65,9.99),(21.68,9.2),(22.45,7.95),
                  (23.6,7.52),(24.47,8.4),(25.65,8.74),(26.75,8.5),
                  (27.62,7.93),(28.08,6.68)],'gasket',n=32)
    for i in range(4):
        a = tau*(i+.12)/4
        petal = tip.space(lambda x,y,z: (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z))
        petal.box(5.15,0,27.55,7.44,6.57,3.34,'oxide',r=2.9,b=1.47,n=4)
    tip.turn(0,0,[(27,4.2),(28.6,4.6),(29.37,4.1),(29.65,3.3)],'palm',n=24)
    tip.disc(0,0,29.45,1.51,.92,'gunmetal',n=16,b=.31,tile='slot')
    # The lower detail is visible only in silhouette under the raised centre.
    face.turn(-15,-19,[(7,5.7),(14,7),(17.6,6.55),(19.9,5.43),
                       (20.2,4.92)],'black',n=24)
    face.turn(-15,-19,[(19.55,4.1),(21.35,4.2),(22.25,3.92),(22.72,3.1)],
              'rubber',n=24)


def build(kit):
    _band(kit.part('SM_TJ_In_BootBand'))
    _handle(kit.part('SM_TJ_In_CentreGrip'))
    _shell(kit.part('SM_TJ_In_GripCap'))
    _crown(kit.part('SM_TJ_In_GripCrown'))
    _thumb(_face(kit.part('SM_TJ_In_ThumbRest')))
