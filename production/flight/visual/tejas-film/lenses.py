"""Camera tracks for the movie. Dimensions are in the artwork's local space."""
from math import radians, sin, cos, exp, pi
from mathutils import Vector as V, Quaternion, Euler
from cut import ease,mix,ramp,INSIDE,UP
from hardware import key,panel
from light import aim,axes

def macro(name,u):
    k=ease(u,.48)
    if name=='insert':
        basis=key
        t=key(-52.7+24*k,-2.1-12.8*k,25.02)
        side=(-.933+.521*k,.237-.347*k,.903)
        span=.074+.027*k
        lens=70
        roll=5.5-4*k
        f=5.9
        focus=.015*(1-ramp(-.03,.3,u))-.002+.0025*k
    elif name=='test':
        basis=key
        t=key(6.7+18.2*k,-65.4-2.1*k,25.13)
        side=(.665-.42*k,-.255+.358*k,.971)
        span=.106-.009*k
        lens=76
        roll=2.1-4.75*k
        f=6.6
        focus=.002-.014*(ramp(.10,.36,u)-ramp(.67,.99,u))
    elif name=='horizon':
        basis=panel
        t=panel(-178.+38.7*k,36.-59*k,30.5)
        side=(.496-.334*k,.195-.361*k,1.)
        span=.126+.075*k
        lens=67
        roll=-5.+7*k
        f=5.4
        focus=-.003+.009*ramp(.07,.68,u)
    elif name=='eye':
        at=V((3.061-.148*k,.073-.073*k,2.616+.065*k))
        t=V((3.394,.057*(1-k),2.348+.034*k+.211*ramp(.57,1.,u)))
        lens=26.85-9.7*ease(u,.15)-3.73*sin(pi*k)
        return at,aim(at,t,1.6-1.6*k),lens,(t-at).length,4.9
    x,y,n=axes(basis)
    vec=(x*side[0]+y*side[1]+n*side[2]).normalized()
    at=t+vec*(span*lens/36)
    return at,aim(at,t,roll),lens,(t-at).length+focus,f

def move(shot,frame,z):
    name=shot.name
    u=shot.position(frame)
    if name in INSIDE:
        p,q,mm,focus,f=macro(name,u)
        return V((0,0,0)),Quaternion(),p+V((0,0,z)),q,mm,focus,f,None
    from flight import track
    return track(shot,frame,z)
