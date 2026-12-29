"""Provisional mould split and tactile side details. No control functions."""
from math import cos, sin, tau, sqrt
import forms
import throttle
from guide_l import _retain


def _lerp(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def _centre(row):
    return tuple(sum(col)/len(row) for col in zip(*row))


def _vector(a,b):
    return tuple(x-y for x,y in zip(a,b))


def _unit(v):
    r=sqrt(sum(x*x for x in v))
    return tuple(x/r for x in v)


def _cross(a,b):
    x,y,z=a
    u,v,w=b
    return y*w-z*v,z*u-x*w,x*v-y*u


def _gland(mount, pale):
    # Seat the wide flange in the compound curve. Return the narrow tip
    # into a small well so it reads as part of the same moulding.
    mount.turn(0,0,[(-1.67,3.29),(.25,3.58),(.74,3.36),(.92,3.05),
                     (.92,2.58),(.5,2.41)],'black',n=20)
    mount.turn(0,0,[(.28,2.55),(1.21,2.55),(1.68,2.25),(1.81,1.84)],
               'darkmetal',n=14)
    if pale:
        mount.turn(0,0,[(1.47,1.9),(2.21,2.12),(3.12,2.06),(3.63,1.58)],
                   'cap',n=12,tile='index')
    else:
        mount.turn(0,0,[(1.41,1.84),(1.89,2.11),(2.80,2.14),(3.02,1.82)],
                   'rubber',n=16)
        for v,w in ((-.94,2.5),(0.,3.2),(.94,2.5)):
            mount.box(0,v,3.10,w,.57,.43,'cap',.18,.09,2)


def _pad(grip, stock, split, caps):
    """Pick up the existing palm section rather than refitting its ends."""
    start,n,first,_=stock.solids[11]
    if n!=19*36 or stock.patches[first+1]!=('rubber','palm'):
        raise ValueError('Review the C08 palm')
    rows=[stock.vertices[i:i+36] for i in range(start,start+n,36)]
    if split:
        # A shallow joint winding around the existing ring. The recessed
        # course shares its two edges with the rubber shell.
        left,right=rows[9:11]
        courses=[]
        for along,inset in ((.37,0.),(.43,.09),(.49,.28),(.57,.32),(.64,.09),(.7,0.)):
            row=[_lerp(a,b,along+.11*sin(tau*i/36)) for i,(a,b) in enumerate(zip(left,right))]
            mid=_centre(row)
            courses.append([_lerp(point,mid,inset/18.) for point in row])
        base=len(grip.shape.faces)
        grip.rows([*rows[:10],*courses,*rows[10:]],'rubber',side_tile='palm')
        for col in range(36):
            grip.shape.patches[base+1+12*36+col]=('black',None)
        # Both cap islands retain the artist's original projection.
        grip.shape.uvs[base]=stock.uvs[first]
        grip.shape.uvs[-1]=stock.uvs[first+18*36+1]
    else:
        _retain(grip,stock,[11])
    if caps:
        for a,t,pale in ((6,.39,False),(8,.56,True)):
            def point(col):
                return _lerp(rows[a][col],rows[a+1][col],t)
            anchor=point(18)
            across=_unit(_vector(rows[a+1][18],rows[a][18]))
            high=_unit(_vector(point(17),point(19)))
            out=_unit(_cross(across,high))
            if sum(k*h for k,h in zip(out,_vector(anchor,_centre(rows[a]))))<0:
                out=tuple(-k for k in out)
            high=_unit(_cross(out,across))
            def plane(u,v,d):
                return tuple(p+x*u+y*v+h*d for p,x,y,h in zip(anchor,across,high,out))
            _gland(grip.space(plane),pale)


def build(kit,split=True,caps=True):
    old=forms.Kit()
    throttle.build(old)
    stock=old.parts['PowerGrip']
    grip=kit.part('PowerGrip')
    _retain(grip,stock,range(11))
    _pad(grip,stock,split,caps)
    _retain(grip,stock,range(12,len(stock.solids)))
