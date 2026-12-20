"""Approximate vacant seat angle, local obliques and inside checks.
Temporary cameras use the unchanged r31 projection and lights.
"""
from pathlib import Path
base=Path('production/flight/visual/r31/review/look.py')
a,b=base.read_text().split('for k in jobs:\n    f,eye,target,')
exec(compile(a,str(base),'exec'))
observations.update({
 'vacant':(73,(2.743,-.017,3.065),(3.085,0,2.274),46.,'day'),
 'loop':(73,(2.948,0,2.636),(3.156,0,2.282),30.,'day'),
 'loopSun':(73,(2.948,0,2.636),(3.156,0,2.282),30.,'sweepL'),
 'loopDim':(1,(2.948,0,2.636),(3.156,0,2.282),30.,'dark'),
 'fromLeft':(73,(3.028,.185,2.432),(3.159,0,2.28),47.,'day'),
 'fromRight':(73,(3.067,-.174,2.422),(3.159,0,2.28),47.,'sweepR'),
 'gap':(73,(3.18,.153,2.346),(3.175,0,2.288),49.,'day'),
 'gapR':(73,(3.19,-.153,2.346),(3.175,0,2.288),49.,'sweepL'),
 'hand':(373,(2.913,0,2.681),(3.193,0,2.31),52.,'day')})
exec(compile('for k in jobs:\n    f,eye,target,'+b.replace('base=sha(c.__file__)', 'base=sha(c.__file__),parent_script=sha(base)'),str(base),'exec'))
