"""Short seams stowed and in motion. Same day and grazing lights
for the two aircraft, frame-registered against the saved body."""
from pathlib import Path
p=Path("production/flight/visual/r28/review/near.py")
src=p.read_text().replace('for item in jobs:',"""
c.lenses.update(plan=((.0,.015,-1),(.1,0,1.63),15.72),
                bays=((.005,.001,-1),(.1,0,1.63),15.65),
                detail=((0,.005,-1),(2.481,0,1.39),1.637),
                left=((.85,1,-.31),(2.59,0,1.37),2.28),
                right=((-1,-.85,-.35),(2.59,0,1.37),2.28),
                edgeL=((-.43,1,-.74),(2.36,0,1.36),1.87),
                edgeR=((-.43,-1,-.74),(2.36,0,1.36),1.87))
for item in jobs:""")
exec(compile(src,str(p),'exec'))
