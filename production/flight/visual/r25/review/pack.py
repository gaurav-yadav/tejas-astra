"""Match and pack the collar comparison. The original references stay local.
Run with the project Python at the repository root after see.py on both files.
"""
from pathlib import Path
from PIL import Image
import hashlib,json
root=Path('production/evidence')
ev=root/'mac-visual-r25'
save=ev/'views'
save.mkdir(exist_ok=True)
here=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=Path('production/flight/motion/capture.py')
def package(path,file):
    img=save/file
    with Image.open(path)as im:
        im.save(img,'WEBP',quality=97,method=5)
    return 'views/'+file,sha(img)
items={};sources={};artifacts={};angles={}
for n in (24,25):
    tag=f'mac-visual-r{n}'
    current=root/tag
    source=sha(current/f'Tejas-Mk1-visual-r{n}.blend')
    assert source==load(current/'study.json')['sha256']==load(current/'reopen.json')['sha256']
    sources[n]=source
    work=Path('.research')/tag/'shots'/f'metal{n}'
    for file in sorted(work.glob('*.json')):
        key=file.stem
        pic=file.with_suffix('.png')
        d=load(file)
        assert d['source']==source and d['image']==sha(pic)
        assert d.get('base',d['capture'])==sha(base)
        if d['lens']!='stern':assert sha(here/'see.py')==d['capture']
        assert Image.open(pic).size==tuple(d['size']) and d['samples']==7
        a={k:v for k,v in d.items()if k not in ('source','image')}
        assert angles.setdefault(key,a)==a,key
        info=items.setdefault(key,dict(size=d['size'],frame=d['frame']))
        assert str(n)not in info
        dest,digest=package(pic,f'{n}-{key}.webp')
        info[str(n)]=dest
        artifacts[dest]=dict(source=source,original=d['image'],packed=digest)
        if 'photo' not in d:continue
        k=d['lens']
        path=Path('References')/d['photo']
        assert d['photo_digest']==sha(path)
        info.update(ref='../../../'+str(path),native=Image.open(path).size,crop=d['crop'],grid=d['crop'][2:])
        assert d['previous']==sha(root/'mac-visual-r23/captures.json')
        x,y,w,h=d['crop']
        assert x>=0 and y>=0 and x+w<=info['native'][0]and y+h<=info['native'][1]
        assert abs(w*d['size'][1]/h-d['size'][0])<=w/h
assert len(items)==14 and len(artifacts)==28 and all('25'in p for p in items.values())
assert sum('ref'in p for p in items.values())==5
(ev/'views.js').write_text('const pictures='+json.dumps(items,indent=1)+';\n')
(ev/'captures.json').write_text(json.dumps(dict(sources=sources,pairs=len(items),images=artifacts,cameras=angles,
            pack=sha(__file__),note='M, V, L, P and R are closer crops using the earlier approximate projections. Original images stay local. Other views compare finishes at the same lights and poses.'),indent=1)+'\n')
print(len(items),'pairs',len(artifacts),'images')
