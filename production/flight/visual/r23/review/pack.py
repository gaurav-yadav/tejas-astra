"""Review images and two-axis placement checks. Run project Python from the
repository root. Sources remain outside the viewer. Only locally created
renderings, point selections and source identifiers are packaged.
"""
from pathlib import Path
from PIL import Image
import hashlib,json,numpy as np,itertools,sys
root=Path('production/evidence')
ev=root/'mac-visual-r23'
save=ev/'views'
save.mkdir(exist_ok=True)
here=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=Path('production/flight/motion/capture.py')
fresh=here.parents[1]/'r12/review/fresh.py'
initial=root/'mac-visual-r10/brakes/spacing.json'
records=load(initial)['plates']
from16=root/'mac-visual-r16/study.json'
strip=load(from16)['changes']['fit']
study=load(ev/'study.json')
def coords(points):
    a,b,c,p=np.array(points,dtype=float)
    return np.linalg.solve(np.c_[a-b,b-c],p-b)
def quantify(points):
    points=np.array(points,dtype=float)
    checks=np.array([coords(points+np.array(a).reshape(4,2))for a in itertools.product((-3,3),repeat=8)])
    return dict(points=points.round(3).tolist(),placement=coords(points).round(4).tolist(),
                low=checks.min(0).round(4).tolist(),high=checks.max(0).round(4).tolist())
def pivot(k):
    # Store picks on the original reference crops. V uses the r10 wider grid
    # to recover the corner that lies outside the detail crop.
    if k=='L':
        return [[109,128],[163,131],[155,103],[169,142],[130,136]]
    q=records[k]
    p=np.array(q['photo']['points'][:4],float)
    if k=='V':
        x,y,w,h=q['source_crop']
        p=p*[w,h]/q['grid']+[x-1550,y-604]
    return np.vstack([p,dict(M=[239,353],P=[313,241],V=[570,475])[k]]).tolist()
def projected(d,xyz):
    # Photo crop grid. Verify the calculation on the light-strip centroid
    # against the Blender camera projection recorded during capture.
    z=-.03 if d['frame']==337 else -.266
    q=np.linalg.inv(d['transform'])@np.r_[np.array(xyz)+[0.,0.,z],1.]
    x,y=d['shift'];w,h=d['size'];a,b=d['crop'][2:]
    return np.array([a*(.5-x+q[0]/d['span']),b*(.5+(y-q[1]/d['span'])*w/h)]).round(3)
def probes(k,d):
    side=d['side']
    v=projected(d,strip['SM_TJ_AftStrip_'+side]['centre'])
    assert np.linalg.norm(v-d['projected'][3])<.01
    taper=study['changes']['details'][int(side=='R')]
    assert taper['name']=='SM_TJ_AftTaper_'+side
    # Fifth legacy capture point is on the much higher SM_TJ_AftInset,
    # unrelated to the new taper. Keep only the first four common points.
    return d['projected'][:4]+[projected(d,taper['centre']).tolist()]
def package(path,file):
    img=save/file
    with Image.open(path)as im:
        im.save(img,'WEBP',quality=97,method=5)
    return 'views/'+file,sha(img)
items={};sources={};artifacts={};angles={};tests={}
preview='--preview'in sys.argv
for n in (22,23):
    tag=f'mac-visual-r{n}'
    current=root/tag
    source=sha(current/f'Tejas-Mk1-visual-r{n}.blend')
    assert source==load(current/'study.json')['sha256']==load(current/'reopen.json')['sha256']
    sources[n]=source
    for folder in ('strip','aft'):
        if preview and folder=='aft':continue
        work=Path('.research')/tag/'shots'/(folder+str(n))
        for file in sorted(work.glob('*.json')):
            key=file.stem
            pic=file.with_suffix('.png')
            d=load(file)
            assert d['source']==source and d['image']==sha(pic)
            assert d.get('base',d['capture'])==sha(base)
            if folder=='strip'and d['lens']!='plateR':
                assert sha(here/'matches.py')==d['capture']
                assert d['registration']==sha(Path(d['origin']))
            if folder=='aft':assert d['wrapper']==sha(fresh)and not d['persistence']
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
            if k not in ['M','P','L','V']:continue
            photo=pivot(k)
            new=probes(k,d)
            indices=[1,3,4]if k=='V'else [0,1,3,4]
            labels=['forward lower corner','aft lower corner','aft upper corner','pale strip','taper']
            info.update(names=[labels[j]for j in indices],reference=[photo[j]for j in indices],
                        marks22=[new[j]for j in indices[:-1]],marks23=[new[j]for j in indices])
            if k!='L':
                tests[k]=dict(crop=d['crop'],photo=quantify([photo[j]for j in [0,1,2,4]]),
                        model=quantify([new[j]for j in [0,1,2,4]]))
                assert max(abs(x-y)for x,y in zip(tests[k]['model']['placement'],tests[k]['photo']['placement']))<.08
if preview:items={k:p for k,p in items.items()if '23'in p}
else:
    assert len(items)==23 and len(artifacts)==46 and all('23'in p for p in items.values())
assert len(tests)==3
method=dict(order=['forward lower corner','aft lower corner','aft upper corner','taper centre'],
  meaning=['fraction of the lower edge forward from its aft corner','fraction of the rear edge below the lower corner'],
  inherited=[sha(initial),sha(from16)],comparisons=tests,
  sensitivity='Vary the four contributing picks by plus or minus three crop pixels in all 256 corner combinations. V projects the earlier wide-image picks into its crop. These ranges omit parallax, crop choice, curved surfaces and identification error.',
  limits='Approximate points on photos, mesh points for both lower corners and the taper centre on 23. No measured dimensions. The 22 overlays omit the absent feature. L is too small to score.')
(ev/'placement.json').write_text(json.dumps(method,indent=1)+'\n')
(ev/'views.js').write_text('const pictures='+json.dumps(items,indent=1)+';\n')
(ev/'captures.json').write_text(json.dumps(dict(sources=sources,pairs=len(items),images=artifacts,cameras=angles,
            pack=sha(Path(__file__)),note='Projected positions from matches.py include an unused sample on the original upper inset. The four common landmarks and new point are handled separately in placement.json.'),indent=1)+'\n')
print('Images',len(artifacts),'pairs',len(items),'estimates',[(k,d['model']['placement'])for k,d in tests.items()])
