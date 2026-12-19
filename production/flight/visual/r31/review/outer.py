"""Same-camera exterior recheck on 31. Publish only original Blender
views. Keep both profile references on the local research machine.
Studio 20 and rear camera 21 are the respective comparison sources.
"""
import json,hashlib
from pathlib import Path
from PIL import Image
base=Path('production/evidence')
art=Path('production/flight/visual')
here=Path(__file__).resolve().parent
dest=base/'mac-visual-r31'
target=dest/'airframe'
target.mkdir(exist_ok=True)
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def pack(path,web):
    with Image.open(path)as image:
        assert image.mode=='RGB'
        if not web.exists():image.save(web,lossless=True,method=4)
        with Image.open(web)as verify:assert image.tobytes()==verify.convert('RGB').tobytes()
    return h(web)
def folder(r):return base/('mac-visual-r'+str(r))
digests={}
for n in (20,21,31):
    d=read(folder(n)/'study.json')
    digests[n]=h(folder(n)/d['file'])
    assert digests[n]==d['sha256']==read(folder(n)/'reopen.json')['sha256']
pairs={}
checks={}
for group,other,old,pattern,count in [('outer',20,'stilld','*.json',19),('aftcheck',21,'detail','rearWing-*.json',5)]:
    scratch=lambda n:Path('.research')/folder(n).name/'shots'
    files=[p for p in sorted((scratch(31)/group).glob(pattern))if p.stem!='wheel-0145']
    assert len(files)==count
    for p in files:
        stem=p.stem
        a=scratch(other)/old/p.name
        record={}
        for rev,j in ((other,a),(31,p)):
            d=read(j)
            image=j.with_suffix('.png')
            assert d['source']==digests[rev] and d['image']==h(image)
            assert d['projection']=='ORTHO' and d['capture']==h(art.parent/'motion/capture.py')
            assert d['stage']==h(art/'r14/review/track.py')
            caller=art/'r20/review/studio.py' if other==20 else (art.parent/'motion/combined/shoot.py'if rev==21 else here/'rear.py')
            assert d['wrapper']==h(caller)
            same={k:v for k,v in d.items() if k not in ('wrapper','image','source')}
            assert record.setdefault('camera',same)==same
            web=target/f'{rev}-{stem}.webp'
            # The earlier viewers contain compressed copies. Use the
            # source pixels again for direct examination of grain and seams.
            if rev==20:
                old_web=folder(20)/'views'/web.name
                assert h(old_web)==read(folder(20)/'captures.json')['webp']['views/'+web.name]
            url='airframe/'+web.name
            record[str(rev)]=dict(path=url,webp=pack(image,web),original=d['image'],wrapper=h(caller))
        pairs[stem]=dict(frame=d['frame'],size=d['size'],earlier=other,old=record[str(other)]['path'],current=record['31']['path'])
        checks[stem]=record
def local(key,alias,source,crop,zone,pins,marks):
    d=dict(pairs[alias])
    img=Path('References')/source
    with Image.open(img)as im:size=list(im.size)
    assert crop[2]*zone[3]==zone[2]*crop[3]
    for bounds,box,pts in [(size,crop,pins),(d['size'],zone,marks)]:
        x,y,w,ht=box
        assert 0<=x<x+w<=bounds[0] and 0<=y<y+ht<=bounds[1]
        assert all(0<=i<w and 0<=j<ht for i,j in pts)
    d.update(crop=crop,zone=zone,native=size,ref='../../../'+str(img),reference=pins,location=marks,
             names=['rear lens','side lip','end of projection'],digest=h(img))
    pairs[key]=d
local('AFP','finRRake-0001','Finish-19f/AFP-LA5021.jpg',[329,1105,432,243],[224,0,480,270],
      [[62,147],[225,119],[365,117]],[[84,125],[209,108],[409,111]])
local('V01','finRRake-0001','AviationWall/AW_03-34.jpg',[191,569,496,279],[224,0,480,270],
      [[54,152],[252,124],[401,138]],[[84,125],[209,108],[409,111]])
assert len(checks)==24 and len(pairs)==26
js=dest/'outer.js'
js.write_text('const pictures='+json.dumps(pairs,indent=1)+';\n')
(dest/'airframe.json').write_text(json.dumps(dict(sources=digests,checks=checks,viewer=h(js),builder=h(Path(__file__)),
    limit='The camera and light are matched between the two model versions. The photo crops differ in viewpoint and light. Compare regions and silhouettes only.'),indent=1)+'\n')
print('24 unique pairs, 2 local photo crops')
