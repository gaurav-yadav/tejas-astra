"""Reference crops and fixed 23 / 24 comparisons. Package only rendered art,
camera metadata and manual guides. Source frames stay local. Run project Python.
"""
from pathlib import Path
import json,hashlib,sys
from PIL import Image
base=Path('production/evidence')
ev=base/'mac-visual-r24'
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
 'front':dict(crop=[230,121,920,350],zone=[230,70,920,350],
    names=['left shoulder','right shoulder','left standby','right bezel corner'],
    reference=[[153,77],[742,38],[234,189],[775,240]],
    render=[[151,86],[744,48],[248,166],[795,193]]),
 'A2':dict(crop=[650,740,560,336],zone=[407,492,380,228],
    names=['brow begins','upper turn','outer elbow','top of narrow strip'],
    reference=[[222,37],[353,53],[445,142],[425,152]],
    render=[[185,70],[263,69],[317,151],[304,154]]),
 'A3':dict(crop=[650,740,560,336],zone=[437,482,380,228],
    names=['brow begins','upper turn','outer elbow','top of narrow strip'],
    reference=[[248,68],[380,83],[481,162],[455,170]],
    render=[[172,63],[246,62],[302,127],[288,132]])}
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
for n in (23,24):
    name=f'mac-visual-r{n}'
    folder=base/name
    digest=sha(folder/f'Tejas-Mk1-visual-r{n}.blend')
    assert digest==load(folder/'study.json')['sha256']==load(folder/'reopen.json')['sha256']
    origins[n]=digest
    work=Path('.research')/name/'shots'/f'shade{n}'
    for f in sorted(work.glob('*.json')):
        p=f.with_suffix('.png')
        d=load(f);k=d['lens']
        assert d['image']==sha(p)and d['source']==digest and d['samples']==7 and d['size'][0]==1280
        assert d['capture']==sha(cam if k=='panel'else rig)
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
if preview:views={k:d for k,d in views.items()if '24'in d}
else:
    assert len(views)==24 and len(renders)==48 and all('24'in d for d in views.values())
    assert set(locations)<=set(views)
(ev/'views.js').write_text('const pictures='+json.dumps(views,indent=1)+';\n')
(ev/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,
  comparisons=len(views),pack=sha(self),previous=sha(previous),locations=locations,
  limits='Hand picks in separate close crops. The lip and neighbouring controls are common guide marks on the two renders. Lens distortion, perspective and the actual eye remain open.'),indent=1)+'\n')
print(len(views),'pairs',len(renders),'records')
