"""Build the offline r36 framing and legibility comparison.
No photography or live data. Reopens saved images and checks all pairs
before publishing the index. Optional --test uses only the 720p daylight
set in project scratch for a layout rehearsal.
"""
from pathlib import Path
from PIL import Image
import json,math,hashlib,sys
import numpy as np
here=Path(__file__).resolve().parent
ev=Path('production/evidence')
work=Path('.research/mac-visual-r36')
test=sys.argv[1:]==['--test']
assert test or len(sys.argv)==1
folder=(work/'optic-test' if test else ev/'mac-eye-36')
folder.mkdir(exist_ok=True)
views=folder/'views'
views.mkdir(exist_ok=True)
read=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
base=ev/'mac-visual-r36'
digest=sha(base/'Tejas-Mk1-visual-r36.blend')
proof=read(work/'field.json')
assert digest==read(base/'study.json')['sha256']==read(base/'reopen.json')['sha256']==proof['source']
assert proof['script']==sha(here/'field.py') and proof['optics']==sha(here.parent/'views.py')
assert proof['frame']==373 and proof['source_grid']==[1280,720]
sizes=[1280]if test else [1280,1920]
lights=['day']if test else ['day','dim']
data=dict(source=digest,frame=373,grid=proof['grid'],basis=proof['source_grid'],eye=proof['eye'],
    casts=sha(work/'field.json'),shoot=sha(here/'sight.py'),build=sha(Path(__file__)),
    widths=sizes,lights=lights,views={},preview=test)
for key,pose in proof['fields'].items():
    variants={}
    pair=None
    for width in sizes:
        for light in lights:
            name=f'{key}-{light}-{width}'
            f=work/'shots/eyes'/(name+'.json')
            png=f.with_suffix('.png')
            d=read(f)
            assert d['shoot']==data['shoot']and d['optics']==proof['optics']
            assert d['capture']==sha(here.parents[1]/'motion/capture.py')
            assert d['light_reference']==sha(here.parents[1]/'visual/r26/review/see.py')
            assert d['source']==digest and d['image']==sha(png)
            assert d['frame']==373 and d['samples']==10
            assert d['eye']==proof['eye'] and d['key']==key
            assert d['hfov']==pose['hfov'] and d['pitch']==pose['pitch']
            assert abs(2*math.degrees(math.atan(d['sensor_width']*.5/d['focal_length']))-d['hfov'])<.0002
            assert np.max(np.abs(np.array(d['matrix'])-np.array(pose['transform'])))<1.e-6
            assert d['resolution']==[width,width*9//16] and d['pixel_aspect']==[1.,1.]
            assert d['light']==light and d['gain']==(1. if light=='day' else .205)
            if pair is None:pair=d
            for k,v in pair.items():
                if k=='lamps':
                    assert v.keys()==d['lamps'].keys()
                    assert all(abs(power*d['gain']-d['lamps'][n])<.0002 for n,power in v.items())
                elif k not in ('resolution','gain','image','light'):assert v==d[k],k
            dest=views/(name+'.webp')
            with Image.open(png)as pic:
                assert list(pic.size)==d['resolution']and pic.mode=='RGB'
                if not dest.exists():pic.save(dest,method=4,lossless=True)
                with Image.open(dest)as disk:assert disk.convert('RGB').tobytes()==pic.tobytes()
            variants[f'{light}-{width}']=dict(file='views/'+dest.name,sha256=sha(dest),**d)
    data['views'][key]=dict(pose=pose,images=variants)
print('Verified',len(data['views'])*len(sizes)*len(lights),'source images from',digest)
(folder/'field.json').write_bytes((work/'field.json').read_bytes())
(folder/'captures.json').write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
# Keep the viewer self-contained on file URLs. Do not fetch the JSON using HTTP.
browser=dict(widths=sizes,lights=lights,frame=373,grid=proof['grid'],preview=test,
    poses={k:{n:v for n,v in d.items() if n in ('pitch','hfov','blocked','outlines','in_frame')}for k,d in proof['fields'].items()})
template=(here/'view.html.in').read_text()
assert template.count('@@DATA@@')==1
(folder/'review.html').write_text(template.replace('@@DATA@@',json.dumps(browser,separators=(',',':'))))
