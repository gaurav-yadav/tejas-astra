"""Reference crops and fixed 26 / 27 comparisons. Package only rendered art,
camera metadata and manual guides. Source frames stay local. Run project Python.
"""
from pathlib import Path
import json,hashlib,sys
from PIL import Image
base=Path('production/evidence')
ev=base/'mac-visual-r27'
out=ev/'views'
out.mkdir(exist_ok=True)
self=Path(__file__).resolve()
rig=self.parents[2]/'r26/review/see.py'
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
# Four close studies and two deliberately contrasting contextual sources.
# Only the three wider front views use the estimated film poses above.
close={
    'rim':('Frontlines-03m26s.png',[918,222,104,130],[[53,43],[55,60],[58,77]]),
    'sun':('LIMA-03m05s5.png',[980,865,80,100],[[41,29],[41,40],[40,55]]),
    'shade':('LIMA-03m08s5.png',[985,825,80,100],[[43,29],[43,42],[42,55]]),
    'turn':('LIMA-03m18s.png',[915,752,216,162],[[119,79],[119,92],[118,104]]),
    'photo':('DDR-2019-cockpit.jpg',[565,318,128,96],[[94,50],[91,62],[88,75]]),
    'show':('HAL-2019-00m15s.jpg',[976,283,128,96],[[80,33],[81,43],[81,56]])}
guide={}
for k,(file,crop,pins)in close.items():
    src=Path('References/Cockpit-19')/file
    oblique=k in ('turn','photo','show')
    zone=[261,2,688,516]if oblique else[304,0,416,520]
    marks=[[355,193],[350,250],[365,334]]if oblique else[[214,163],[211,245],[220,368]]
    locations[k]=dict(crop=crop,zone=zone,names=['upper centre','lower border','lower face'],reference=pins,render=marks)
    guide[k]=dict(photo='Cockpit-19/'+file,photo_digest=sha(src),previous=sha(previous))
def unpack(k,meta):
    if k in guide:meta={**meta,**guide[k]}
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
allowed=set('upper front A2 A3 forward left right pilot dark openEye panel'.split())
for n in (26,27):
    name=f'mac-visual-r{n}'
    folder=base/name
    digest=sha(folder/f'Tejas-Mk1-visual-r{n}.blend')
    assert digest==load(folder/'study.json')['sha256']==load(folder/'reopen.json')['sha256']
    origins[n]=digest
    work=Path('.research')/name/'shots'
    for f in sorted((work/f'card{n}').glob('*.json'))+sorted((work/f'edge{n}').glob('*.json')):
        p=f.with_suffix('.png')
        d=load(f);k=d['lens']
        if f.parent.name.startswith('edge'):
            if k=='wheel':continue
            assert d['capture']==sha(self.with_name('mark.py')) and d['shared']==sha(rig)
            assert d['samples']==7 and d['size']==[960,540]
            assert k in close
        else:
            if k not in allowed:continue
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
if 'turn'in views:
    for k in ['photo','show']:
        views[k]=unpack(k,poses['turn'])
        views[k].update({n:p for n,p in views['turn'].items()if n in ['26','27']})
if preview:views={k:d for k,d in views.items()if '27'in d}
else:
    assert len(views)==17 and len(renders)==30 and all('27'in d for d in views.values())
    assert set(locations)<=set(views)
(ev/'views.js').write_text('const pictures='+json.dumps(views,indent=1)+';\n')
(ev/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,
  comparisons=len(views),unique_pairs=len(poses),detail_references=guide,pack=sha(self),previous=sha(previous),locations=locations,
  limits='The three full cockpit estimates reuse earlier camera poses. Close views compare the local markings under different light and perspective. The DDR and HAL contexts reuse the turn view. Markers identify features, including the same region when a stripe is absent. Lens distortion, perspective and the actual eye remain open.'),indent=1)+'\n')
print(len(views),'comparisons',len(poses),'unique pairs',len(renders),'images')
