"""C10 upholstery in V82 model coordinates. Shaping and compressions are illustrative."""
from math import cos, exp, sin, pi, tau
from upholstery import _stations, _section


def bell(t):
    return exp(-t*t)


def _back(part):
    # Retain the original incline and width where the side frames meet the fabric.
    cover = part.space(lambda z,y,d:(2864.+d-110*(z-2219)/386.,y,z))
    sections = []
    for z,end in _stations(2219.,2605.,23.,36):
        h = z-2412.
        width = 178.7-21*end-2.1*bell((h-135)/68)
        def crown(y):
            a = abs(y)
            press = 5.25*bell((h-46)/75)*bell((y+3)/67)
            press += 1.65*bell((a-109)/30)*bell((h-76)/96)
            roll = 2.65*bell((h+73)/54)*bell(y/93)
            border = 1.46*bell((a-65)/7)*bell((h-18)/125)
            tuck = .0
            for row,slope in ((-121,.33),(-81,-.45),(68,.6),(142,-.42)):
                p = (h-row-slope*(a-103)-.041*y)/8
                tuck += (1.64*bell(p)-1.06*bell(p-1.63))*bell((a-113)/41)
            top = 1.5*bell((h-144)/17)*sin(y*.18+.63)*bell(y/79)
            return 92.-21*end+(1-end)*(roll-press-border-tuck-top)
        sections.append(_section(z,-width,width,1.2+20*end,crown,15-9*end,32,
                                 lambda t:sin(t*pi)*(1.04+.3*cos(h/61))))
    cover.rows(sections,'binding',side_tile='back')


def _shoulder(part,sign,label):
    # Local X follows the V82 shoulder support. The original web remains a
    # separate object. Keep a small inset beneath it and fuller edges outside.
    def locate(run,y,depth):
        offset = depth-19.5
        return (2922.258-.23771*run+.97134*offset,
                sign*(109+y),2342.269+.97134*run+.23771*offset)

    sections = []
    for run,end in _stations(0.,263.,15.0,24):
        radius = 33.87-12.25*end-.9*bell((run-107)/45)
        delta = .61*sin(run/38+.21*sign)
        def crown(y):
            valley = 1.78*bell((y-2)/17)*bell((run-152)/85)
            margin = .63*bell((abs(y)-21)/5)
            wrinkle = 0.
            for loc,slope in ((34.,.26),(55.,-.34),(153.,.51),(203.,-.26),(224.,.18)):
                d = (run-loc-slope*y+sign*2)/4.9
                wrinkle += (1.26*bell(d)-.65*bell(d+1.3))*bell((abs(y)-24)/13)
            return 39.-11.6*end+(1-end)*(margin-valley-wrinkle)
        sections.append(_section(run,delta-radius,delta+radius,1.7+8*end,crown,
                                 9.-6*end,11,lambda t:.62*sin(t*pi)))
    part.space(locate).rows(sections,'olive',side_tile='pad:'+label)


def build(kit):
    _back(kit.part('SM_TJ_Backrest'))
    for sign,tag in ((1,'L'),(-1,'R')):
        _shoulder(kit.part('SM_TJ_ShoulderPad_'+tag),sign,tag)
