"""Align review camera across Y to fit the full length and span."""
from pathlib import Path
p=Path("production/flight/visual/r28/review/near.py")
src=p.read_text().replace('for item in jobs:',"""
c.lenses['plan']=((.0,.015,-1),(.1,0,1.63),15.72)
for item in jobs:""")
exec(compile(src,str(p),'exec'))
