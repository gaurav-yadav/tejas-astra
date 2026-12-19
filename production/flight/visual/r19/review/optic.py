"""Read the six-corner upper pane at the same offsets and in shade. The
centre view uses the stored eye. Tests with an index suffix use the same
optical centre and change only field of view or head position as labelled.
"""
import hashlib
from pathlib import Path
p=Path('production/flight/visual/r13/review/photograph.py')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='040b3bbcba41fb3fad93ce4c0d82b6db35c238f2260ed754f86e7799a0d2d9fc'
add="""for key,dy,dz,tilt in [('pane',0,0,-2),('edgeL',.072,0,-2),('edgeR',-.072,0,-2),
                       ('above',0,.046,-6.6),('below',0,-.048,2.8)]:
    views.LOOKS[key]=(-dy*102,tilt,39)
    offsets[key]=(0,dy,dz)
views.LOOKS.update(crown=(0,29,86),track=(-33,24,102),outside=(0,-7,75))
"""
source=p.read_text()
assert source.count('worldlights=')==1
exec(compile(source.replace('worldlights=',add+'worldlights='),str(p),'exec'))
