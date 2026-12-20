"""Temporary seated and exterior lenses for the two canopy rims.
The review eye stays in its original position. The moving body has only
its saved motion. Example -- arcs 1216 6 forward:1 rightArch:1,73
"""
import bpy,sys,hashlib,json,math
from pathlib import Path
home32=Path('production/flight')
sys.path[:0]=[str((home32/'motion').resolve()),str((home32/'cockpit').resolve())]
digest=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
import views
assert digest(views.__file__)=='279c65e1bd7d0840d12fe37daea4ec402e90d83a2ba595e963e27232b38c8aea'
assert digest(home32/'motion/capture.py')=='b98cb15dd6af50832c4f49fdb8940aef6bfed771ab10237a17ae83347bd4c20a'
views.LOOKS.update(leftArch=(26,4,44),rightArch=(-26,4,44),glanceUp=(0,9,58),hold=(-32,20,102))
i=sys.argv.index('--')+4
cases=sys.argv[i:]
sys.argv[i:]=['forward:1']
import capture as c
c.r.use_persistent_data=False
for suffix,sg in [('L',1),('R',-1)]:
    c.lenses['windscreen'+suffix]=((-.21,sg,.16),(3.502,.191*sg,2.587),1.47)
    c.lenses['canopy'+suffix]=((.65,sg,.277),(3.105,-.20,2.773),2.86)
    c.lenses['lip'+suffix]=((.81,sg,.123),(3.43,-.241,2.72),1.69)
for case in cases:
    label,ranges=case.split(':')
    for v in ranges.split(','):
        parts=list(map(int,v.split('-')))
        for f in range(parts[0],parts[-1]+1):
            camera=label.rstrip('!')
            c.capture(label,f)
            path=c.out/(label.replace('!','Rake')+'-%04d.json'%f)
            d=json.loads(path.read_text())
            assert d['source']==c.info['sha256'] and digest(path.with_suffix('.png'))==d['image']
            assert d['frame']==f and d['lens']==camera
            assert d['capture']==digest(c.__file__)
            seated=camera in views.LOOKS
            assert d['projection']==('PERSP' if seated else 'ORTHO')
            if seated:
                p=views.LOOKS[camera]
                assert max(abs(d['transform'][j][3]-views.EYE[j]) for j in range(3))<2e-6
                d.update(eye=list(views.EYE),angles=list(p))
            d.update(lenses=digest(__file__),views=digest(views.__file__))
            path.write_text(json.dumps(d,indent=1)+'\n')
assert c.sha(c.source)==c.info['sha256']
