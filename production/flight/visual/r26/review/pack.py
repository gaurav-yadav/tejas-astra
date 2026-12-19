"""Reference crops and fixed 25 / 26 comparisons. Package only rendered art,
camera metadata and manual guides. Source frames stay local. Run project Python.
"""
from pathlib import Path
import json,hashlib,sys
from PIL import Image
base=Path('production/evidence')
ev=base/'mac-visual-r26'
out=ev/'views'
out.mkdir(exist_ok=True)
self=Path(__file__).resolve()
rig=self.with_name('see.py')
cam=Path('production/flight/motion/capture.py')
previous=base/'mac-visual-r21/captures.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text())
# Crop groups. The film frames and the renders have distinct frames of
# reference. These picks identify visible features, not measured 3D points.
locations={
 'front':dict(crop=[630,95,530,318],zone=[700,80,420,252],
    names=['visible green face','outboard square','right display keys','keypad bottom key'],
    reference=[[297,154],[343,172],[302,275],[259,174]],
    render=[[226,118],[260,124],[224,198],[114,208]]),
 'A2':dict(crop=[650,740,560,336],zone=[407,492,380,228],
    names=['upper face in shadow','outboard square','right display keys','upper outer strip'],
    reference=[[307,96],[371,99],[325,180],[417,188]],
    render=[[221,114],[258,115],[229,163],[303,178]]),
 'A3':dict(crop=[650,740,560,336],zone=[437,482,380,228],
    names=['upper face in shadow','outboard square','right display keys','upper outer strip'],
    reference=[[340,125],[400,119],[340,206],[448,205]],
    render=[[211,101],[247,101],[222,146],[288,155]])}
def unpack(k,meta):
    info=dict(frame=meta['frame'],size=meta['size'])
    if k in locations:
        cfg=locations[k].copy()
        path=Path('References')/meta['photo']
        assert sha(path)==meta['photo_digest']and sha(previous)==meta['previous']
        native=Image.open(path).size
        picks=cfg.pop('render')
        for frame,crop,marks in [(native,cfg['crop'],cfg['reference']),(meta['size'],cfg['zone'],picks)]:
            x,y,w,h=crop
            assert 0<=x<x+w<=frame[0]and 0<=y<y+h<=frame[1]
            assert all(0<=p<w and 0<=q<h for p,q in marks)
        assert cfg['crop'][2]*cfg['zone'][3]==cfg['crop'][3]*cfg['zone'][2]
        info.update(ref='../../../'+str(path),native=native,location=picks,**cfg)
    return info
preview='--preview'in sys.argv
origins={};poses={};views={};renders={}
for n in (25,26):
    name=f'mac-visual-r{n}'
    folder=base/name
    digest=sha(folder/f'Tejas-Mk1-visual-r{n}.blend')
    assert digest==load(folder/'study.json')['sha256']==load(folder/'reopen.json')['sha256']
    origins[n]=digest
    work=Path('.research')/name/'shots'
    focus={'face','dim','start','retract','landing','rest'}
    for f in sorted((work/f'card{n}').glob('*.json'))+sorted((work/f'focus{n}').glob('*.json'))+sorted((work/f'raised{n}').glob('high-*.json')):
        p=f.with_suffix('.png')
        d=load(f);k=d['lens']
        if f.parent.name.startswith('raised'):
            assert k=='high'and d['aim']=='raisedEye'and d['projection']=='PERSP'
            assert d['samples']==8 and d['size']==[1280,720]
            assert d['capture']==sha(self.with_name('raised.py')) and d['shared']==sha(rig)
        elif f.parent.name.startswith('focus'):
            if k=='wheel':continue
            assert k in focus and d['size']==[1088,612]and d['samples']==7
            assert d['capture']==sha(self.with_name('face.py')) and d['shared']==sha(rig)
            assert len(d['points'])==8
        else:
            if k in focus or k=='high':continue
            assert d['samples']==8 and d['size'][0]==1280
            assert d['capture']==sha(cam if k=='panel'else rig)
        assert d['projection']=='PERSP',k
        assert d['image']==sha(p)and d['source']==digest
        if k!='panel':assert d['base']==sha(cam)
        else:assert d['frame']==373 and not d['tanks']
        common={k1:v for k1,v in d.items()if k1 not in ('image','source')}
        assert common==poses.setdefault(k,common),k
        row=views.setdefault(k,unpack(k,d))
        assert str(n)not in row
        dest=out/f'{n}-{k}.webp'
        if not preview or not dest.exists():
            with Image.open(p)as im:
                assert list(im.size)==d['size']
                im.save(dest,'WEBP',quality=97,method=4)
        row[str(n)]='views/'+dest.name
        renders[row[str(n)]]=dict(source=digest,render=d['image'],sha256=sha(dest))
if preview:views={k:d for k,d in views.items()if '26'in d}
else:
    assert len(views)==20 and len(renders)==40 and all('26'in d for d in views.values())
    assert set(locations)<=set(views)
(ev/'views.js').write_text('const pictures='+json.dumps(views,indent=1)+';\n')
(ev/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,
  comparisons=len(views),pack=sha(self),previous=sha(previous),locations=locations,
  limits='Hand picks in separate close crops. The upper face is partly hidden behind the keypad in Frontlines, and almost black in both LIMA frames. Brightness, symbols and the simulated page layout are art choices. Lens distortion, perspective and the actual eye remain open.'),indent=1)+'\n')
print(len(views),'pairs',len(renders),'records')
