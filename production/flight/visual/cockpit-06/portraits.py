"""Oblique inspection rig in artwork space, separate from the matched H01 cameras."""
from math import radians
from mathutils import Vector, Matrix, Quaternion
from hardware import key, panel

# Target in the existing art coordinate frame, camera offset direction, field
# width at the focus plane, focal length, roll and width/height ratio.
def cabin(x,y,z):
    return Vector((-.001*z,-.001*x,.001*y))

def seat(x,y,z):
    return Vector((.001*z,.001*x,.001*y))

frames={
    'sweep': (panel,(-41,23,24),(.285,.26,1),.579,34,-3,1.66),
    'row': (panel,(0,60,28),(.113,.174,1),.479,42,2,1.84),
    'cluster': (panel,(-69,58,21),(-.25,.18,1),.324,53,3,1.25),
    'plinth': (panel,(89,41,27),(.22,.25,1),.335,54,-2,1.25),
    'vertical': (panel,(0,9,34),(.035,.28,1),.226,60,0,.73),
    'closeup': (key,(0,-10,18),(.17,.36,1),.181,64,-1,1.),
    'screen': (panel,(-153,-18,28),(.23,.27,1),.205,67,1,1.),
    'caution': (panel,(-134,88,12),(.16,.11,1),.143,73,-1,1.36),
    'warning': (panel,(173,86,9),(-.32,.08,1),.135,72,-3,1.38),
    'guard': (panel,(-216,-70,31),(.27,.42,1),.11,74,4,1.18),
    'bridge': (panel,(0,60,30),(-.12,.14,1),.487,46,0,2.1),
    'station': (panel,(135,18,22),(-.33,.16,1),.298,52,2,1.12),
    'port': (panel,(-130,21,23),(.245,.22,1),.317,53,-2,1.19),
    'digits': (key,(-49,13,24),(.6,.42,1),.062,88,-4,1.14),
    'keeper': (panel,(206,44,34),(-.42,.67,1),.057,86,-4,1.12),
    'sill': (panel,(-174,-78,36),(-.61,.34,1),.121,68,3,1.25),
    'window': (key,(28,7,23),(.55,.52,1),.122,75,-2,1.12),
    'lip': (panel,(-162,45,38),(.62,.07,1),.14,75,2,1.56),
    'grip': (cabin,(2,2324,-3252),(.67,1,.5),.146,51,-4,1.03),
    'power': (cabin,(-228,2376,-3207),(.65,1,.7),.18,48,1,1.19),
    'right': (cabin,(227,2276,-3313),(-.23,1,.65),.19,52,4,1.13),
    'web': (seat,(126,2632,2853),(-.45,.32,1),.182,55,4,1.12),
    'harness': (seat,(0,2500,2900),(.12,.35,1),.442,47,-3,1.16),
    'head': (seat,(0,2678,2730),(-.41,.19,1),.391,49,2,1.3),
    'type': (key,(-3,-9,23),(-.31,.14,1),.187,78,3,1.06),
    'pad': (key,(-44,6,24),(-.58,.41,.91),.081,83,6,1.24),
    'trim': (panel,(192,28,32),(-.67,.26,1),.077,75,-6,1.22),
    'faceplate': (panel,(-153,-20,29),(.28,.24,1),.194,70,-2,1.025),
    'rotary': (key,(3,-69,24),(-.36,-.21,.99),.114,75,-3,1.67),
    'corner': (panel,(-186,26,31),(.57,.25,.95),.113,79,-3,1.3)
}

def aim(p,t,roll):
    return Matrix.Translation(p)@((t-p).to_track_quat('-Z','Y')@
        Quaternion((0,0,1),radians(roll))).to_matrix().to_4x4()

def track(name):
    """Ninety-six camera samples per shot. The aircraft stays at frame one."""
    from math import cos, pi
    shot,index=name[:-3],int(name[-3:])
    assert shot in ('pad','faceplate','web','type','trim') and 0<=index<96
    return shot,-cos(pi*index/95)

def setup(name,light):
    travel=0
    if name[-3:].isdigit():
        name,travel=track(name)
    fn,centre,eye,width,lens,roll,ratio=frames[name]
    x,y,z=eye
    eye=(x+.235*travel,y+.068*travel,z)
    roll+=2.3*travel
    t=fn(*centre)
    u=(fn(1,0,0)-fn(0,0,0)).normalized()
    up=(fn(0,1,0)-fn(0,0,0)).normalized()
    n=u.cross(up).normalized()
    v=n.cross(u)
    def vec(x,y,z):
        return u*x+v*y+n*z
    dist=width*lens/36
    p=t+vec(*eye).normalized()*dist
    lamps=[]
    def card(x,y,z,w,h,energy,tint,angle=0):
        a=t+vec(x,y,z)
        lamps.append(dict(type='AREA',pose=aim(a,t,angle),size=[w,h],tint=tint,watts=energy))
    assert light in ('sun','shade','rim','noon','warm')
    if light in ('noon','warm'):
        # Wider, higher cards for a clean daylight reading at pilot distance.
        card(-.03,.285,.34,.58,.29,1.85,(.62,.78,1),-8)
        card(.24,.012,.254,.27,.41,.59,(.76,.835,.95),18)
        card(-.185,-.126,.31,.31,.19,.24,(1,.86,.73),-10)
        if light=='noon':
            card(.315,.336,.31,.09,.07,4.8,(1,.938,.819),24)
        else:
            card(-.272,.212,.25,.135,.113,3.6,(1,.8,.6),-27)
        return dict(pose=aim(p,t,roll),lens=lens,shift=[0,0],size=[ratio,1],lamps=lamps,focus=dist)
    # A broad sky, a narrow canopy edge and warm bounce from below.
    card(.04,.145,.164,.29,.127,.39,(.55,.72,1),10)
    card(-.14,-.101,.21,.207,.128,.081,(1,.82,.65),18)
    card(.198,.064,.028,.018,.104,.103,(.669,.78,1),23)
    if light=='sun':
        card(-.204+.075*travel,.125-.056*travel,.102+.053*travel,.046,.061,1.14,(1,.765,.51),-21)
    elif light=='rim':
        card(.166,.14,.044,.024,.112,.706,(1,.785,.546),33)
    else:
        card(-.195,.08,.168,.094,.212,.477,(.79,.891,1),-12)
    if name in ('trim','corner','rotary'):
        # Lift the undercut on the upper sill and the shadow below the display.
        card(-.07,-.038,.11,.064,.095,.184,(.83,.904,1),-28)
    return dict(pose=aim(p,t,roll),lens=lens,shift=[0,0],size=[ratio,1],lamps=lamps,focus=dist)
