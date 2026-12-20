"""Package matched offline rear deck and eye views. Only original renders are encoded.
Load real photography through local relative paths in the review page.
"""
from pathlib import Path
from PIL import Image
import json,hashlib,sys
base=Path('production/evidence')
here=Path(__file__).resolve().parent
ev=base/'mac-visual-r17'
out=ev/'views';out.mkdir(exist_ok=True)
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
prior=base/'mac-visual-r12/views.js'
angles=json.loads(prior.read_text().partition('=')[2].split(';\n')[0])
sources={}
images={}
entries={}
cameras={}
for version,tag in [(16,'deck'),(17,'casec'),(16,'shadow'),(17,'shadow'),(17,'gaze')]:
    rev=f'mac-visual-r{version}'
    path=base/rev
    stage=Path('.research')/rev/'shots'/tag
    selected=sha(path/f'Tejas-Mk1-visual-r{version}.blend')
    assert selected==load(path/'study.json')['sha256']==load(path/'reopen.json')['sha256']
    sources[version]=selected
    if version==17 and tag!='gaze':
        assert selected==sha(Path('.research')/rev/'work/c/Tejas-Mk1-visual-r17.blend')
    for p in sorted(stage.glob('*.png')):
        if p.name.startswith('glassL'):continue
        m=load(p.with_suffix('.json'))
        assert m['source']==selected and m['image']==sha(p)
        if tag=='gaze':
            assert m['capture']==sha(here/'eyes.py')or (m['lens']=='panel'and m['capture']==sha('production/flight/motion/capture.py'))
        else:assert m['capture']==sha(here/'deck.py')
        k=p.stem.rsplit('-',1)[0]
        f=m['frame'];code=f'{k}/{f}'
        row=entries.setdefault(code,dict(key=k,frame=f,size=m['size']))
        assert str(version)not in row
        dest=out/f'{version}-{k}-{f}.webp'
        if not dest.exists() or dest.stat().st_mtime<p.stat().st_mtime:
            image=Image.open(p)
            assert image.size==tuple(m['size'])
            image.save(dest,quality=95,method=5)
        filename=str(dest.relative_to(ev));row[str(version)]=filename
        images[filename]=dict(m,output=sha(dest))
        if m.get('offset')is not None:row.update(offset=m['offset'],angles=m['projection'])
        if tag=='gaze':
            row['eye']=True
        else:
            fingerprint={k:v for k,v in m.items()if k not in ['source','image']}
            if code in cameras:assert fingerprint==cameras[code],code
            cameras[code]=fingerprint
            if m['prior']:
                moment=k+str(f) if k=='A'else m['prior']
                opt=angles[moment]
                row.update(ref=opt['photo'],crop=m['crop']or opt['crop'],fit=moment)
            if k in ('rimK','b1'):
                file,crop=('Finish-19b/WAC-open.jpg',[0,0,2250,1500])if k=='rimK'else('Cockpit-19/IAF-00m32s8.jpg',[28,210,1567,971])
                row.update(ref='../../../References/'+file,crop=crop,fit='context')
# The pins are landmarks picked by eye on separate images. Avoid matching hidden corners.
pins={
 'Aft/73':(['Upper rail','Pale cover corner','Transition above lower block','Fixed arch'],
    [416,300],[[74,57],[248,122],[263,155],[281,53]],
    [[80,54],[221,130],[231,151],[272,75]],[[80,54],[237,131],[253,151],[272,75]]),
 'Bft/73':(['Fixed arch','Upper face region','Exposed lower end'],
    [490,350],[[342,99],[345,179],[345,237]],
    [[320,113],[309,166],[316,226]],[[320,113],[309,166],[317,227]])}
for code,(labels,grid,*sets)in pins.items():
    if code in entries:entries[code].update(landmarks=labels,grid=grid,picks=sets)
links={}
for code,row in entries.items():
    if 'ref'in row:
        photo=(ev/row['ref']).resolve()
        x,y,w,h=row['crop']
        W,H=Image.open(photo).size
        assert x>=0 and y>=0 and x+w<=W and y+h<=H
        links[row['ref']]=dict(sha256=sha(photo),native=[W,H])
        row['native']=[W,H]
if '--preview'not in sys.argv:
    assert all('17'in row and (row.get('eye') or '16'in row) for row in entries.values())
    assert len(cameras)==26 and len(entries)==40 and len(images)==66,(len(entries),len(images))
    assert sources[16]==load(ev/'study.json')['direct_parent_sha256']
    assert load(ev/'display-check.json')['source']==sources[17]
    for test in ('canopy','housing'):assert load(ev/(test+'-check.json'))['sha256']==sources[17]
    record=dict(sources=sources,pack=sha(__file__),parent_views=sha(prior),
      cameras='A / B use the stationary 12 long-lens fits. Aft / Bft are tighter crops of these. Guide 17 and Bengaluru reuse perspective estimates. WAC and IAF B1 are feature comparisons only. No occupant. Visual pins picked by eye on the named grids. Open rim and equipment differ between aircraft.',references=links,picks=pins,images=images)
    (ev/'captures.json').write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
(ev/'views.js').write_text('const shots = '+json.dumps({k:v for k,v in entries.items() if '17'in v},separators=(',',':'))+';\n')
print('Setup',len(cameras),'all',len(entries),len(images),'reference files',len(links))
