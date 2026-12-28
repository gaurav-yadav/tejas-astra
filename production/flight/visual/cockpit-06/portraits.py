"""Oblique inspection rig in artwork space, separate from the matched H01 cameras."""
from math import radians
from mathutils import Vector, Matrix, Quaternion
from hardware import key, panel

# Target in the existing art coordinate frame, camera offset direction, field
# width at the focus plane, focal length, roll and width/height ratio.
frames={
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

def setup(name,light):
    fn,centre,eye,width,lens,roll,ratio=frames[name]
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
    assert light in ('sun','shade','rim')
    # A broad sky, a narrow canopy edge and warm bounce from below.
    card(.04,.145,.164,.29,.127,.39,(.55,.72,1),10)
    card(-.14,-.101,.21,.207,.128,.081,(1,.82,.65),18)
    card(.198,.064,.028,.018,.104,.103,(.669,.78,1),23)
    if light=='sun':
        card(-.204,.125,.102,.046,.061,1.14,(1,.765,.51),-21)
    elif light=='rim':
        card(.166,.14,.044,.024,.112,.706,(1,.785,.546),33)
    else:
        card(-.195,.08,.168,.094,.212,.477,(.79,.891,1),-12)
    if name in ('trim','corner','rotary'):
        # Lift the undercut on the upper sill and the shadow below the display.
        card(-.07,-.038,.11,.064,.095,.184,(.83,.904,1),-28)
    return dict(pose=aim(p,t,roll),lens=lens,shift=[0,0],size=[ratio,1],lamps=lamps,focus=dist)
