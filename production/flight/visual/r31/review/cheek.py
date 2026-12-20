"""Perspective studies around the little panel at either side of the
head pad. Exterior left/right and grazing light, plus a normal distance
view through glass and the current pilot-eye look back. No isolated parts."""
from pathlib import Path
base=Path(__file__).with_name('look.py')
src=base.read_text()
ix=src.index("initial=src.split")
src=src[:ix]+"""
for letter,sense in [('L',1),('R',-1)]:
    for name,frm,eye,point,fov,cue in [
      ('cheek',73,(2.593,.768,2.73),(2.657,.115,2.683),29.,'day'),
      ('side',73,(2.91,1.128,2.749),(2.653,.042,2.674),28.,'day'),
      ('rake',73,(2.805,.687,2.886),(2.664,.136,2.698),36.,'sweep'+letter),
      ('window',1,(2.974,1.155,2.776),(2.748,.062,2.626),39.,'day'),
      ('rearEye',1,(2.913,0,2.681),(2.66,.164,2.635),92.,'day')]:
        mirror=lambda v:(v[0],v[1]*sense,v[2])
        observations[name+letter]=(frm,mirror(eye),mirror(point),fov,cue)
""" +src[ix:]
src=src.replace('lighting=sha(p),','parent_script=sha(base),lighting=sha(p),')
exec(compile(src,str(base),'exec'))
