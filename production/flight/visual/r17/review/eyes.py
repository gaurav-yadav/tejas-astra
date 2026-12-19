"""Independent head-offset photographs. Always start from the stored eye.
An offset is a test camera. No seated location or movement limit is claimed.
"""
from pathlib import Path
import hashlib,sys
here=Path(__file__).resolve().parent
path=here.parents[1]/'r13/review/photograph.py'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='040b3bbcba41fb3fad93ce4c0d82b6db35c238f2260ed754f86e7799a0d2d9fc'
src=path.read_text()
marker='worldlights='
extra="""for side,direction in [('L',1),('R',-1)]:
    for key,off,yaw,tilt,width in [('lean',.055,144,-11,92),('glance',.084,125,-15,83),
                                ('above',.042,115,23,90),('look',0,45,16,77)]:
        k=key+side
        views.LOOKS[k]=(yaw*direction,tilt,width)
        offsets[k]=(0,off*direction,.034 if key in ('above','glance')else 0.)
views.LOOKS.update(bow=(0,3,68),up=(0,52,88),crosswind=(16,-7,78),level=(0,0,92))
"""
assert src.count(marker)==1
exec(compile(src.replace(marker,extra+marker),str(path),'exec'))
