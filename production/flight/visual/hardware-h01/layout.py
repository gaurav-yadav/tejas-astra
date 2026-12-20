"""Artist's placement grid on the r45 housing. The front photo establishes
grouping and order. Recess, switch type, height and optics remain proposals.
"""
from math import pi
rows=(
    ('SP','cross','WP','PG','BG','RT1','R','S','exit'),
    ('1 +','2 N','3 -',None,None,None,None,None,'NAF'),
    ('4 W','5','6 E',None,None,None,None,None,'+'),
    ('7','8 S','9',None,None,None,None,None,'-'),
    ('VAL','0','CAN',None,None,None,None,None,'RT2'),
    ('MFR','up','P',None,None,None,None,None,'EQ'),
    ('left','down','right','bulb','DEC','MAG','LVV','RAS','B/SH'),
)
angles={'up':0.,'down':pi,'left':pi/2,'right':-pi/2}
colours=(
    'PFPMMMPFC',
    'MMM     C',
    'MMM     C',
    'MMM     C',
    'CMC     C',
    'PCP     M',
    'CCCMFFFFF',
)
circular={'SP','cross','WP','R','S','-','VAL','CAN','RT2','MFR','P','EQ','bulb'}
def placements():
    for r,line in enumerate(rows):
        for c,letter in enumerate(line):
            if letter is None:
                continue
            form='circle' if letter in circular else ('arrow' if letter in angles else 'square')
            yield r,c,letter,form,colours[r][c],angles.get(letter,0.)

plate_x=(-54.7,-33.7,-12.3,10.3,31.2,52.05)
plate_names=('TEST','D/N','HUD','CONT','RST','FAIL')
