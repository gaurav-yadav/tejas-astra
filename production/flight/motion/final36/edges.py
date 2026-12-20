"""Render evidence for the main doors, wing ends and fin. All images are
the saved 36 with the studio light. Use the matching recipes in this folder.
"""
import hashlib,json,sys
from pathlib import Path
from PIL import Image
from cameras import REVISION
home=Path(__file__).resolve().parent
work=Path('.research/mac-visual-r36')
ev=Path('production/evidence/mac-flight-36')
images=ev/'edges'
images.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
src=ev.parent/'mac-visual-r36'
study=read(src/'study.json')
assert sha(src/study['file'])==study['sha256']==read(src/'reopen.json')['sha256']==REVISION
poses=[349,373,421]
closing=[289,292,295,300,304,306,308,313,337]
rays=read(work/'cut/turn/joins36.json')
assert rays['script']==sha(home/'surface36.py') and rays['source']==REVISION
assert all(v==0 for f in rays['poses'].values()for v in f.values())
def menu():
    for stem,tool,folder,frames in [('nearPair portPair star','covers','covers36',closing),
            ('highL highR lowL lowR tailL tailR','tips','fine36',poses),('footL footR crestL crestR','fin','fin36',poses)]:
        for lens in stem.split():
            for f in frames:yield lens,tool,folder,f
    yield 'bank','shoot','take1',410
pack={}
for key,script,folder,f in menu():
    label=f'{key}-{f:04}'
    path=work/'shots'/folder/(label+'.png')
    meta=read(path.with_suffix('.json'))
    assert meta['source']==REVISION and meta['image']==sha(path)
    assert meta['lens']==key.removesuffix('Pair') and meta['tanks']==key.endswith('Pair')
    assert meta['samples']==8 and meta['frame']==f and meta['light']=='day'
    assert meta['capture']==sha(home.parent/'capture.py')
    assert meta['size']==([1280,720]if key=='bank'else [960,540])
    assert meta['wrapper'if key=='bank'else 'optic']==sha(home/(script+'.py'))
    dest=images/(label+'.webp')
    im=Image.open(path).convert('RGB')
    if not dest.exists():im.save(dest,lossless=True,method=1)
    assert list(im.size)==meta['size']
    assert Image.open(dest).convert('RGB').tobytes()==im.tobytes()
    pack[label]=dict(source=str(path),render=meta,sha256=sha(dest))
assert len(pack)==58
for name in ('wing','tail'):
    part=rays[name]
    assert pack[part['input'].split('/')[-1]]['render']['image']==part['image']
note=dict(aircraft=REVISION,script=sha(__file__),images=pack,rays=rays)
(ev/'edges.json').write_text(json.dumps(note,indent=1)+'\n')
print(len(pack),'model renders verified against PNG originals')
