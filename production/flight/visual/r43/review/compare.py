"""Package the saved 42 and 43 glass pairs and the four auditions.
Only model renders, including the removable synthetic horizon.
"""
from pathlib import Path
from PIL import Image
import numpy as np
import sys,json,hashlib,math
here=Path(__file__).resolve().parent
base=Path('production/evidence')
ev=base/'mac-visual-r43'
views=ev/'views'
views.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
pairs=dict(line.split()for line in """star star:day:eye:373
port port:day:eye:373
starScene star:scene:eye:373
portScene port:scene:eye:373
glanceR glanceR:hard:eye:373
glanceL glanceL:hard:eye:373
otherR glanceR:back:eye:373
otherL glanceL:back:eye:373
aftL aftL:day:eye:373
aftR aftR:day:eye:373
forward forward:day:eye:373
dim forward:dim:eye:373
starLeft star:hard:left:373
starRight star:hard:right:373
portLeft port:back:left:373
portRight port:back:right:373
above hood:day:eye:373
crownL ridgeL:day:eye:373
crownR ridgeR:day:eye:373
shut coneR:scene:eye:1
rising coneR:scene:eye:42
lift coneR:scene:eye:52
raised coneR:scene:eye:73
return coneR:scene:eye:115
settle coneR:scene:eye:135
closed coneR:scene:eye:145
outerR ext-R:day:eye:1
openR ext-R:day:eye:73
outerL ext-L:day:eye:1
openL ext-L:day:eye:73""".splitlines())
trials=['star','portScene','glanceR','aftL']
sources={}
for n in (42,43):
    folder=base/f'mac-visual-r{n}'
    d=read(folder/'study.json')
    assert sha(folder/d['file'])==d['sha256']==read(folder/'reopen.json')['sha256']
    sources[n]=dict(sha256=d['sha256'],parent=d['direct_parent_sha256'],scripts=d['scripts'])
    for p,h in d['scripts'].items():assert sha(p)==h
assert sources[42]['sha256']==sources[43]['parent']
sets,shots,records={},{},{}
def pack(key,n,option=None):
    trial=bool(option);mode=option or 'saved'
    view,lamp,position,frame=pairs[key].split(':')
    frame=int(frame)
    folder=Path(f'.research/mac-visual-r{n}/shots')/('audition43' if trial else 'glazing')
    path=folder/f'{mode}-{view}-{lamp}-{position}-{frame:04}.json'
    png=path.with_suffix('.png')
    d=read(path)
    assert d['aircraft']==sources[n]['sha256']and d['image']==sha(png)
    assert d['look']==view and d['origin']==position and d['lighting']==lamp
    assert d['frame']==frame and d['method']==mode
    assert d['size']==([640,360]if trial else [1024,576])and d['samples']==(10 if trial else 16)
    assert d['script']==sha(here/'watch.py') and d['base']==sha(here.parents[2]/'motion/capture.py')
    assert d['eyes']==sha(here.parents[2]/'cockpit/views.py')
    assert d['art']==('M_TJ_V19_MovingGlass'if n==42 else 'M_TJ_V43_MovingGlass')
    assert d['horizon_gloss']==(lamp in ('scene','hard','back'))
    xf=np.array(d['recorded_camera'])
    assert abs(np.linalg.det(xf[:3,:3])-1)<2.e-6
    if view.startswith('ext-'):
        assert d['type']=='ORTHO'and d['world']=='Studio • cool horizon'
        vec,t,span,w,h=d['field']
        assert np.allclose(xf[:3,3],t+35*np.array(vec)/np.linalg.norm(vec),atol=1.e-5)
        assert abs(span-d['lens'])<1.e-6
    else:
        assert d['type']=='PERSP' and d['world']=='Review • Sea haze'
        shift={'eye':[0,0,0],'left':[0,.067,.012],'right':[0,-.067,.012]}[position]
        assert np.allclose(xf[:3,3],np.array([2.913,0,2.681])+shift,atol=2.e-6)
        a,b,c=map(math.radians,d['field'])
        assert abs(d['lens']-18/math.tan(c/2))<3.e-6
        assert np.allclose(-xf[:3,2],[math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)],atol=2.e-6)
    name=('test-'if trial else '')+key
    match={k:v for k,v in d.items()if k not in ('aircraft','art','method','image')}
    assert records.setdefault(name,match)==match,name
    image=views/f'{option or n}-{key}.webp'
    with Image.open(png) as im:
        assert im.mode=='RGB' and list(im.size)==d['size']
        if not image.exists():im.save(image,lossless=True,method=1)
        with Image.open(image)as cp:assert cp.convert('RGB').tobytes()==im.tobytes()
    rel='views/'+image.name
    shots[rel]=dict(source=d['aircraft'],render=d['image'],method=d['method'],sha256=sha(image))
    row=sets.setdefault(name,dict(frame=frame,size=d['size']))
    row[option or n]=rel
def dump(p,key,row):
    (ev/p).write_text('const '+key+'='+json.dumps(row,indent=1)+';\n')
for k in trials:
    for opt in ('saved','weight','both','gloss'):pack(k,42,opt)
dump('options.js','choices',{k:sets['test-'+k]for k in trials})
if 'options'in sys.argv:sys.exit(0)
for k in pairs:
    for n in (42,43):pack(k,n)
assert len(shots)==76 and len(sets)==34
for k in trials:
    for prop in ('frame','field','recorded_camera','lighting','horizon_gloss','sun','lens','world','origin'):
        assert records[k][prop]==records['test-'+k][prop]
dump('views.js','views',{k:sets[k]for k in pairs})
def compare(key):
    rgb=[np.asarray(Image.open(ev/sets[key][n]).convert('RGB'),dtype=np.int16)for n in (42,43)]
    d=np.max(np.abs(rgb[0]-rgb[1]),axis=2)
    return dict(rgb_equal=bool(not d.any()),peak_channel_delta=int(d.max()),pixels_at_least_four=int((d>=4).sum()))
(ev/'captures.json').write_text(json.dumps(dict(packer=sha(__file__),sources=sources,images=shots,records=records,
    comparison={k:compare(k)for k in pairs},notes='Matched saved 42 and 43. The four trials use 42 and temporary node choices. Lower trial samples and dimensions. Synthetic horizon and temporary lighting. Pixel deltas include sampling and denoising.'),indent=1)+'\n')
print('Verified',len(shots),'renders')
