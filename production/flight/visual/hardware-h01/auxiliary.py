"""Adjacent strip keys and five split windows visible in the close framing.
The display inserts retain their test artwork. No invented indicator legends.
"""
from math import radians
from hardware import panel,cut,local,rect,Part
from surface import Finish,plain
from fasteners import large_slot,turned_metal
from bezel import group,enamel

def ring(part,xy,w,h,b,case,seal):
    def rim(d):
        return rect(w+d,h+d,.689+d*.5,5,2)
    part.loft(xy,[(rim(extra),b+z,m)for extra,z,m in [
        (1.454,-.271,case),(1.458,.362,case),(1.394,.621,case),
        (1.271,.762,case),(.944,.818,case),(.527,.796,case),
        (.358,.726,seal),(.271,.557,seal),(-.429,.46,seal)]])

def pad(part,xy,w,h,b,cap,side,thick=1.):
    # Differentiate the hard shoulder and the softer insert. The long keys
    # beside each auxiliary display are much shallower than the dial knobs.
    def edge(d):
        return rect(w+d,h+d,.458+d*.375,6,2)
    part.loft(xy,[(edge(d),b+z*thick,m)for d,z,m in [
        (-.027,.296,side),(-.002,.611,side),(-.027,1.686,side),
        (-.054,1.797,cap),(-.123,1.886,cap),(-.267,1.951,cap),
        (-.413,1.987,cap),(-.691,2.017,cap),(-.891,2.024,cap)]])

def windowbank(case,gap,edge,extra):
    # In the 2017 moving image the first is divided vertically, the middle
    # three horizontally, and the last in quadrants. Keep the inserts blank.
    cut('In_ShoulderKeys_L',892,[(0,96),(428,492)])
    bank=Part(group,'Five split windows')
    seat=local(panel,-147,54.143)
    bank.loft(seat,[(rect(w,h,r,5),z,m)for w,h,r,z,m in [
        (90.2,11.756,2.058,7.18,case),(90.169,11.732,2.084,18.036,case),
        (89.831,11.646,1.974,18.699,case),(89.497,11.361,1.789,19.098,case),
        (88.875,10.846,1.413,19.304,case),(88.133,10.153,1.12,19.346,case)]])
    lens=Finish('Opaque split window')
    n=lens.noise(4980,2.47)
    age=lens.noise(149,3.107)
    tint=lens.lerp(age,(.238,.219,.169),(.441,.431,.334))
    tint=lens.lerp(lens.mul(lens.wear,lens.ramp(n,.06,.219)),tint,(.167,.131,.086))
    pearl=lens.finish(tint,lens.ramp(n,.336,.537),.0,lens.relief(n,.291,.000021),.362,
                      **{'Coat Weight':.176,'Coat Roughness':.243})
    for i in range(5):
        cx=-180+i*16.5
        place=local(panel,cx,54.143)
        ring(bank,place,12.637,8.187,19.346,case,gap)
        count_x,count_y=(2 if i in (0,4) else 1),(1 if not i else 2)
        for a in range(count_x):
            for b in range(count_y):
                w,h=12.808/count_x,8.327/count_y
                p=local(panel,cx+(a-(count_x-1)/2)*w,54.143+(b-(count_y-1)/2)*h)
                pad(bank,p,w-.294,h-.294,19.346,pearl,extra,.905)
    bank.finish()

def stripkeys(side,cap,case,gap,edge,alloy):
    name='In_WindowStrip_'+side
    cut(name,392,[(64,160),(192,392)])
    surround=Part(group,'Strip keys '+side)
    centre=-240.7 if side=='L' else 240.7
    for sign in (-1,1):
        u=centre+12.1*sign
        for v in (13.34,24.8,36.26,0.,-13.34,-24.8,-36.26):
            place=local(panel,u,v)
            ring(surround,place,3.379,7.166,18.494,case,gap)
            pad(surround,place,3.379,7.166,18.494,cap,case,1.157)
        for j,v in enumerate((-56.19,48.15)):
            basis=local(panel,centre+13*sign,v,radians(27*sign+j*19))
            def bolt(x,y,z):
                return basis(.423*x,.423*y,18.601+(z-35.56)*.455)
            large_slot(surround,bolt,alloy,edge,gap)
    between=local(panel,centre,0)
    ring(surround,between,7.623,3.587,18.494,case,gap)
    pad(surround,between,7.623,3.587,18.494,cap,case,1.128)
    surround.finish()

def build():
    case=plain('Strip casting',(.016,.018,.023),.424,.157,.261,5610)
    seal=plain('Light trap',(.0054,.0062,.0075),.66,spec=.251)
    insert=enamel('Milk-grey insert',(.186,.207,.197))
    edge=turned_metal('Strip screw edge',(.267,.288,.311),(.347,.32,.281))
    face=turned_metal('Strip screw',(.098,.103,.119),(.151,.129,.096))
    for side in ('L','R'):
        stripkeys(side,insert,case,seal,edge,face)
    windowbank(case,seal,edge,plain('Lens frame',(.095,.085,.067),.452))
