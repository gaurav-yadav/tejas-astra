"""Inspection views, expressed in H01 local art coordinates."""
from hardware import key, panel
from portraits import frames
frames.update({
    'index': (key,(-7,-73,24),(-.62,.24,1),.073,76,-4,1.42),
    'test': (key,(-43,-72,24),(.52,-.12,1),.067,78,2,1.22),
    'adjust': (key,(30,-73,23),(.38,-.14,1),.078,78,-3,1.43),
    'wheel': (panel,(197,27,31),(-.47,.33,1),.079,79,2,1.18),
    'post': (key,(-68,19,18),(-.39,.27,1),.053,84,-3,1.06),
    'lower': (key,(0,-46,24),(.17,.08,1),.179,68,0,1.72)
})
