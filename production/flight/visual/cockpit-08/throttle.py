"""C08 left station. An original visual proposal, not a surveyed Mk1 grip.

The fixed insert and moving assembly retain the two independent Phase 7 objects.
Coordinates and motion are inherited art units rather than real lever dimensions.
"""
from math import cos, sin, pi, tau, radians, copysign

TRAVEL_MM = 55.0
# Bridge the retained transverse ConsoleReturn_L trim at mid-stroke.
PLINTH = 2272.25


def _track(plate):
    # Keep the aft ledge quiet. Follow its gentle pitch up to the guide.
    tail = plate.space(lambda u,v,h:(3068+v,253-u,2250+.057*v+h))
    tail.box(0,0,0,29,154,11,'frame',r=3,b=.9)
    tail.box(0,-4,5.4,24.5,139,3,'panel',r=2.4,b=.6)
    tail.box(0,-5,6.8,13.4,102,1.7,'darkmetal',r=3,b=.4)
    tail.box(0,-5,7.6,10,98,1.2,'black',r=2,b=.25,tile='groove')
    for v in (-65,55):
        tail.disc(0,v,7,2.35,1.35,'steel',n=10,b=.32,tile='fastener')

    q = plate.space(lambda u,v,h:(3211+v,245.5-u,PLINTH+h))
    # A dark floor at the bottom of a clear rectangular passage. Raised runners,
    # witness marks and hard stops remain attached to AftBank_L.
    q.box(-3,0,-12,36,148,21,'frame',r=2.9,b=.8)
    q.box(-2.2,0,-2.1,40,148,4.2,'panel',r=2.4,b=.42)
    q.box(0,8,.15,18.7,126.8,.7,'black',r=1.1,b=.18)
    for sign in (-1,1):
        q.box(11.05*sign,8,1.78,3.6,129,4.4,'darkmetal',r=.8,b=.48,n=2)
        q.box(9.97*sign,8,3.96,1.2,125,.68,'steel',r=.33,b=.14,n=2)
    for y,size in ((-64.5,19.),(72.5,3.)):
        q.box(0,y,1.44,19.3,size,3.7,'black',r=1.1,b=.54,n=2)
    q.box(-17.15,6,.44,7.3,129,1.35,'panel',r=.82,b=.21,n=2,tile='rail')
    for y in (-67.5,69.25):
        for x in (14.53, -17.66):
            q.disc(x,y,.41,1.84,1.22,'steel',n=10,b=.28,tile='fastener')
    q.box(0,-65.3,3.34,15,10,1.12,'cap',r=1,b=.3,n=2,tile='text:IDLE')


def _stem(grip):
    # Rounded moving shoe with a long narrow neck entering the housing.
    p=grip.space(lambda x,y,z:(3207+x,245.5+y,PLINTH+z))
    p.box(0,0,4.5,28.5,15.25,7.3,'black',r=2.6,b=1.2)
    p.box(0,0,7.45,26.3,13.75,4.72,'darkmetal',r=2,b=.63)
    stations=[(5,0,0,10,5),(10,0,0,11.1,5.4),(21,1,-1,11.6,6.1),
              (50,1,-2,12.1,7.4),(68,2,-3,12.8,8.1),(80,2,-4,13.8,9.),
              (88,2,-4.7,14.2,10.6),(98,2,-5.2,14.2,10.6),(109,2,-6,13,9)]
    p.rows([[(x+rx*_squircle(cos(t),.54),y+ry*_squircle(sin(t),.54),z)
             for t in [tau*i/20 for i in range(20)]] for z,x,y,rx,ry in stations],'darkmetal')
    # A shallow channel and a bright pin set into the pilot-facing casting.
    rear=p.space(lambda x,y,z:(-10.7-y*.037-z, -1.3+x-y*.046, 28+y))
    rear.box(0,6,.0,8.6,41,2.6,'frame',r=1.8,b=.55)
    rear.box(0,6,1.16,5.8,37,.82,'panel',r=1.4,b=.24)
    rear.disc(0,18,1.81,2.25,1.3,'steel',n=14,b=.24,tile='slot')
    p.box(2,-4.7,86,32.5,21.4,14,'panel',r=5.3,b=2.1,n=4)
    p.box(2,-4.8,92,33.7,22.3,2.43,'black',r=5.7,b=.86,n=4)
    p.box(2,-4.8,94.2,33.1,22.2,3.2,'darkmetal',r=5.6,b=.84,n=3)
    for v in (-7.5, 6.5):
        rear.box(0,v,1.39,3.7,.76,.71,'black',r=.32,b=.14,n=2)


def _squircle(x,e):
    return copysign(abs(x)**e,x)


def _head(grip):
    # u runs across the end plate, v up its face, d along the palm toward
    # the pilot. The end cap leans back independently from the saddle.
    yaw=radians(24)
    a,b=cos(yaw),sin(yaw)
    def local(u,v,d):
        depth=d - v*.278*max(.0,min(1.,(d+32)/27))
        # Sweep the little-finger end aft. The thumb plate retains its separate rake.
        sweep=max(0.,-d-23)/68
        return (3194+a*u-b*depth-14*sweep*sweep,190-b*u-a*depth,2369+v+.046*d)
    palm=grip.space(local)
    def ring(d,x,y,rw,rh,e,heel=0.):
        pts=[]
        for i in range(36):
            angle=tau*i/36
            cs,ss=cos(angle),sin(angle)
            u,v=_squircle(cs,e),_squircle(ss,e)
            # Slim underside and a soft forward flare around the little finger.
            pts.append((x+rw*u*(1.-.105*max(0,-v))+heel*max(0,-v)**2,
                        y+rh*v+u*1.25,d))
        return pts
    # Rounded outer stop, finger saddle, then a fuller inboard lobe.
    shell=[(-92,3,3,18,12,.78),(-91.3,2,3,21,15,.72),
           (-89,1,3.8,24.2,17.9,.69),(-86,.5,4.5,25.1,18.5,.67),
           (-82,0,5.2,25.3,18.1,.68),(-75,-.4,6,25.2,17.2,.67),
           (-68,-.8,6.1,24.8,16.9,.68),(-63,-.9,5.5,24.4,17,.69),
           (-58,-1,3.5,24.9,18.1,.70),(-51,-1,.6,25.8,20.3,.71),
           (-44,-.65,-1.1,26.9,21.3,.73),(-36,-.4,-1.9,27.6,21.7,.73),
           (-30,0,-2.2,28.25,22.3,.75,1),(-24,.3,-2.5,29.1,23.8,.76,2),
           (-19,.4,-2.4,29.6,25.3,.78,3),(-14,.34,-2.3,29.95,26.8,.8,4),
           (-10,.2,-2.2,30,27.9,.82,4),(-8,0,-2,29.7,28,.83,4.2),
           (-7.4,0,-2,29,27.7,.83,4.2)]
    palm.rows([ring(*station) for station in shell],'rubber',side_tile='palm')
    palm.rows([ring(-7.9,0,-2,29,27.4,.83,4),ring(-5.3,0,-2,29,27.6,.83,4)],'black')
    palm.rows([ring(-6.7,0,-2,29.2,27.8,.83,4.2),
               ring(-6.1,0,-2,30,28.5,.83,4.2),ring(-4.6,0,-2,30.3,29,.83,4.2),
               ring(-2,0,-2,30.1,29,.84,4.2),ring(-.8,0,-2,29.6,28.7,.85,4.2),
               ring(-.1,0,-2,28.6,27.5,.86,4.2)],'cap')
    palm.rows([ring(-.32,0,-2,27.35,26.6,.87,4),ring(.25,0,-2,27.1,26.35,.87,4)],'black')
    palm.rows([ring(.1,0,-2,26.55,25.6,.87,4),ring(.65,0,-2,26,25.1,.87,4),
               ring(.83,0,-2,25.2,24.4,.87,4)],'panel',tile='cheek')
    # A separate mould line wraps around the outboard stop.
    palm.rows([ring(-83.8,0,5.1,25.46,18.44,.68),
               ring(-83,0,5.1,25.72,18.72,.68),
               ring(-82,0,5.25,25.65,18.34,.68)],'cap')
    # Two seated screws on the aft wall and a restrained lower parting line.
    for z,side,v in ((-76,-25.6,5.),(-31,-28.15,-4.)):
        cheek=palm.space(lambda u,h,d:(side-d,v+h,z+u))
        cheek.disc(0,0,-.12,2.5,1.68,'black',n=18,b=.29)
        cheek.disc(0,0,.68,1.54,.46,'darkmetal',n=16,b=.17,tile='fastener')
    for u,v in ((-19.2,8.2),(20.4,-7),(1.5,-22)):
        palm.disc(u,v,1.1,1.96,1.05,'black',n=16,b=.23)
        palm.disc(u,v,1.55,1.38,.56,'darkmetal',n=12,b=.17,tile='fastener')
    _cap(palm)


def _cap(p):
    # Scalloped thumb cup, raised tactile ribs and a small recessed roller.
    u0,v0=-1.4,10.2
    p.turn(u0,v0,[(.4,11.2),(1.3,11.6),(2.,11.4),(2.45,10.6),(2.45,9.5),(1.8,9.0)],
           'darkmetal',n=32)
    p.disc(u0,v0,2.15,9.35,1.72,'black',n=32,b=.42)
    p.turn(u0,v0,[(2.7,7.1),(4,7.8),(4.9,9.15),(5.7,9.42),(6.38,8.92),
                 (6.6,8.1)],'cap',n=10,phase=pi/10,smooth=False)
    p.disc(u0,v0,6.51,7.28,.75,'rubber',n=24,b=.22)
    for j in range(-2,3):
        w=(8.8,12.1,13.35,12.1,8.8)[j+2]
        p.box(u0,v0+j*2.39,7.09,w,1.28,1.08,'cap',r=.5,b=.32,n=2)
    wheel=p.space(lambda u,v,d:(-8+u*.943-v*.333,-10.8+u*.333+v*.943,d))
    wheel.box(0,0,1.01,11.6,15.7,2.6,'darkmetal',r=2.5,b=.67)
    wheel.box(0,0,2.15,10.0,14.36,1.41,'black',r=2,b=.35)
    wheel.space(lambda u,v,d:(d,u,1.15+v)).disc(0,0,0,6.62,8.12,'cap',n=32,b=.35)
    for i in range(-4,5):
        t=radians(i*15)
        wheel.space(lambda x,y,z:(x,y*cos(t)+z*sin(t),1.15-y*sin(t)+z*cos(t))).box(
            0,0,6.55,7.67,.88,.88,'darkmetal',r=.3,b=.16,n=2)
    # Small protected visual accent only. No control binding or function.
    p.turn(10.1,-12,[(.55,6.9),(1.7,6.95),(2.7,6.4),(3.1,5.98),(3.1,5.1),(2.6,4.82)],
           'darkmetal',n=24)
    p.disc(10.1,-12,2.28,5.,1.45,'black',n=24,b=.32)
    p.turn(10.1,-12,[(2.8,3.91),(3.25,4.06),(4.27,4.01),(4.76,3.73),(5.06,2.96),
                      (5.16,1.9)],'red',n=24)


def build(kit):
    _track(kit.part('AftBank_L'))
    grip=kit.part('PowerGrip')
    _stem(grip)
    # Size the crown against the seated C05 panel gap. Keep the sliding shoe
    # on its inherited axis. Relative scale here is an art choice.
    _head(grip.space(lambda x,y,z:(3215+.755*(x-3210),228+.755*(y-208),2390+.775*(z-2369))))
