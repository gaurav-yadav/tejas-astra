"""Compose the low control groups, higher front inset and aft continuation."""
import aft,lens
from consoles import _plate,_test,_label,_group,_key,_dial
from forms import Kit


def station():
    kit=Kit()
    aft.build(kit)
    deck=kit.part('SidePanel_R',lambda u,x,d:(x,-227-u,2272+(x-3290)*.065+d))
    deck.box(0,3313.5,-6.1,73.6,127,5.4,'paint',1.6,.6,2)
    lens.front(deck)
    deck.box(0,3306,-2.58,66,4.66,3.15,'frame',1,.27,2)
    deck.box(0,3306,-.93,43,2.1,.76,'black',.59,.16,2)
    for u in (-27.,27.):
        deck.disc(u,3306,-.81,1.7,.72,'steel',12,.13,tile='slot')

    deck.box(0,3276,-1.97,1.72,49,4.12,'paint',.66,.23,2)
    integral=_plate(deck,-18.5,3276,35.2,52)
    bank=_group(integral,0,0,30,39,'INTEGRAL')
    for u,name,angle in ((-7.4,'DIM',36),(7.4,'BRT',-24)):
        _dial(bank,u,0,angle,6.85)
        _label(bank,u,-11,name)
    local=_plate(deck,18.5,3276,35.2,52)
    keys=_group(local,0,7,31,18,'LOCAL')
    for u,name in zip((-10,0,10),'ABC'):
        _key(keys,u,-2,name,name=='B',7.2,8)
    _test(local,-8,-10)
    _label(local,-8,-19,'TEST')
    _dial(local,7,-10,18,6.5)
    _label(local,7,-19,'DIM')
    return kit
