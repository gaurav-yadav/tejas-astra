"""Apparent width and visibility of the short-door joins. One common
wide underside and low grazing views of both sides with the wheels in."""
from pathlib import Path
p=Path("production/flight/visual/r28/review/near.py")
src=p.read_text().replace('for item in jobs:',"""
c.lenses.update(belly=((.005,.001,-1),(.1,0,1.63),15.65),
                joinedL=((.85,1,-.31),(2.59,0,1.37),2.28),
                joinedR=((-1,-.85,-.35),(2.59,0,1.37),2.28))
for item in jobs:""")
exec(compile(src,str(p),'exec'))
