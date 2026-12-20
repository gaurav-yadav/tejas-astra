"""First Light · Offline edit. Shot limits in the movie are zero-based, end-exclusive.
Each pair on the right is a range on H01's 1–673 visual timeline, in Blender frames.
"""
from typing import NamedTuple

FPS,WIDTH,HEIGHT = 24,1920,804
AIRCRAFT = '7b16ab70783ee5f54790ff20eb01d1c75f73c2b6cc6a066f69d8203a557de39d'

class Shot(NamedTuple):
    name: str
    start: int
    stop: int
    first: float
    last: float

    @property
    def count(self):
        return self.stop-self.start

    def position(self,frame):
        return (frame-self.start)/(self.count-1)

    def pose(self,frame):
        return self.first+(self.last-self.first)*self.position(frame)

SHOTS = [
    Shot('insert',     0,   90,  73,  78),
    Shot('test',      90,  150,  78,  81),
    Shot('horizon',  150,  240,  81,  87),
    Shot('eye',      240,  360,  87,  94),
    Shot('canopy',   360,  465,  94, 148),
    Shot('pair',     465,  540, 145, 192),
    Shot('jetpipe',  540,  600, 192, 194),
    Shot('rotate',   600,  720, 194, 237),
    Shot('fold',     720,  840, 237, 340),
    Shot('pass',     840,  930, 340, 349),
    Shot('edges',    930, 1020, 349, 403),
    Shot('delta',   1020, 1140, 403, 468),
    Shot('extend',  1140, 1260, 468, 565),
    Shot('short',   1260, 1350, 565, 566),
    Shot('settle',  1350, 1410, 566, 595),
    Shot('brakes',  1410, 1500, 595, 620),
    Shot('coast',   1500, 1560, 620, 658),
    Shot('home',    1560, 1680, 658, 673),
]
N = SHOTS[-1].stop
assert N==70*FPS and SHOTS[4].start==15*FPS
assert all(a.stop==b.start for a,b in zip(SHOTS,SHOTS[1:]))
INSIDE = {s.name for s in SHOTS[:4]}
UP = {'fold','pass','edges','delta','extend'}

def mix(a,b,u):
    return a+(b-a)*u

def ramp(a,b,u):
    u=max(0.,min(1.,(u-a)/(b-a)))
    return u*u*(3.-2.*u)

def ease(u,portion=.56):
    return mix(u,ramp(0,1,u),portion)
