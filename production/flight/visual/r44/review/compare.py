"""Place the two identically framed wing studies side by side, preserving
the reference paths and registration data locally. Store artwork only.
"""
from pathlib import Path
import hashlib,json
from PIL import Image
here=Path(__file__).resolve().parent
ev=Path('production/evidence')
dest=ev/'mac-visual-r44'
(dest/'views').mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
studies={};views={};captures={}
for n in [43,44]:
    folder=ev/f'mac-visual-r{n}'
    s=read(folder/'study.json')
    assert sha(folder/s['file'])==s['sha256']==read(folder/'reopen.json')['sha256']
    assert all(sha(p)==h for p,h in s['scripts'].items())
    studies[n]=s['sha256']
assert studies[43]==s['direct_parent_sha256']
shots="bankR:337 bankL:337 bank:337 awR:1 awL:1 aw:1 highR:349,373,421 highL:349,373,421 lowR:373,421 lowL:373,421 overR:349 overL:349 leadingL:349 leadingR:349 lensR:337 lensL:337 rearR:373 rearL:421 edgeL:373 edgeR:421 turnL:373 turnR:421 tailAll:421 top:349 faceAll:349".split()
def series():
    for spec in shots:
        name,times=spec.split(':')
        frames=times.split(',')
        for j in frames:
            f=int(j)
            key=name+(j if len(frames)>1 and f!=(421 if name.startswith('high')else 373)else '')
            yield key,name,f
for key,name,f in series():
    assert key not in views
    view=dict(frame=f)
    records=[]
    for n,source in studies.items():
        folder=Path(f'.research/mac-visual-r{n}/shots/final44')
        path=folder/f'{name}-{f:04}.json'
        img=path.with_suffix('.png')
        d=read(path)
        assert d['source']==source and d['image']==sha(img)
        assert d['camera']==sha(here/'angles.py') and d['studio']==sha(here.parents[2]/'motion/capture.py')
        assert d['frame']==f and d['kind']==name and d['samples']==9 and d['clean']
        assert d['size'][0]==1056
        records.append({k:v for k,v in d.items() if k not in ('source','image')})
        file=f'views/{n}-{key}.webp'
        pixels=Image.open(img).convert('RGB')
        assert list(pixels.size)==d['size']
        pixels.save(dest/file,lossless=True,method=2)
        assert Image.open(dest/file).convert('RGB').tobytes()==pixels.tobytes()
        captures[file]=dict(sha256=sha(dest/file),source=source,render=d,png=str(img))
        view[n]=file
        view['size']=d['size']
    assert records[0]==records[1],key
    t=d['recipe']
    if 'crop'in t:
        assert t['file']==sha(t['path'])
        assert list(Image.open(t['path']).size)==t['size']
        label='LA-5018 · MoD'if name.startswith('bank')else 'AW04 · earlier fit'
        view['local']=dict(path='../../../'+t['path'],label=label,size=t['size'],crop=t['crop'],digest=t['file'])
    views[key]=view
assert len(captures)==62,len(captures)
(dest/'views.js').write_text('const views='+json.dumps(views,indent=1,ensure_ascii=False)+';\n')
manifest=dict(studies=studies,script=sha(__file__),images=captures,
    method='Equal camera and light records within each pair. Native dimensions and local crop boxes in pixels. The after view uses the saved model, with synthetic lighting. Each encoded RGB image was checked against the original render.')
(dest/'captures.json').write_text(json.dumps(manifest,indent=1)+'\n')
print(len(captures),list(views))
