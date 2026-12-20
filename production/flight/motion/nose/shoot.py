"""Capture Blender 28. Use -- rollout 768 4 145-337,469-657
The front and profile shots reuse the fixed world floor. The two airborne
views change sides to see each small door while following the fuselage.
"""
from pathlib import Path
import sys,hashlib
here=Path(__file__).parent
sys.path.insert(0,str(here))
from takes import FRAMES,lens
near=Path('production/flight/visual/r28/review/near.py')
assert hashlib.sha256(near.read_bytes()).hexdigest()=='e43e55a399eb57d529e8fa407275cc1d0e785eeca63191a8292fa014e5c16d6e'
head,loop=near.read_text().split('for item in jobs:')
exec(compile(head,str(near),'exec'))
assert c.info['sha256']=='53ee26f324f05885d99a4775e0cdba670cee3c940210ca59b49110ea6eb5f197'
c.lenses.update(retractR=((.24,-1,-.565),(3.117,0,.98),4.067),
                extendL=((-0.649,1,-.82),(3.076,0,1.034),3.728))
frames=[]
for job in jobs:
    for part in job.split(','):
        limits=list(map(int,part.split('-')))
        frames.extend(range(limits[0],limits[-1]+1))
assert set(frames)<=set(FRAMES) and len(set(frames))==len(frames)
jobs=[f'{lens(f)}:{f}'for f in frames]
code='for item in jobs:'+loop
code=code.replace('info.update(wrapper=',"info.update(takes=c.sha(here/'takes.py'),near=c.sha(near),wrapper=")
exec(compile(code,str(near),'exec'))
