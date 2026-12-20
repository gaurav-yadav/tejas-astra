"""Package the local, no-save material test plus the two taper trials.
The selected trial is byte-for-byte the selected copy. Keep the failed
trial's lower edge visible. No source photographs are copied.
"""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
ev=Path('production/evidence/mac-visual-r23')
here=Path(__file__).resolve().parent
folder=ev/'detail';folder.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text())
out=dict(test=sha(__file__),captures={},window=[840,560,872,564],
    scope='Average RGB code value across a small patch of the old return. Sample is from the full-resolution right view. A local diagnostic only.')
for rev,tag in [(22,'abase'),(22,'anoink'),(22,'anoghost'),(23,'testb'),(23,'testd')]:
    stage=Path(f'.research/mac-visual-r{rev}')
    src=Path('production/evidence')/f'mac-visual-r{rev}' if rev==22 else stage/'work'/tag[-1]
    study=read(src/'study.json')
    assert sha(src/study['file'])==study['sha256']
    if tag=='testd':assert study['sha256']==sha(ev/study['file'])
    if tag=='testb':assert study['sha256']!=sha(ev/study['file'])
    for key,box in [('plateRRake-0001',(300,466,1020,622)),('plateL-0601',(247,345,967,655))]:
        p=stage/'shots'/tag/(key+'.png')
        d=read(p.with_suffix('.json'))
        assert d['source']==study['sha256']and d['image']==sha(p)and not d['persistence']
        assert d['capture']==sha('production/flight/motion/capture.py')
        if rev==22:
            assert d['test']==tag and d['wrapper']==sha(here/'isolate.py')
        else:assert d['wrapper']==sha(here.parents[1]/'r12/review/fresh.py')
        common={n:d[n]for n in ('frame','light','transform','tanks','projection','span','size','samples')}
        assert common==out.setdefault(key,common)
        dest=folder/f'{tag}-{key[5]}.webp'
        im=Image.open(p).convert('RGB')
        im.crop(box).save(dest,'WEBP',lossless=True,method=5)
        assert np.array_equal(np.asarray(im.crop(box)),np.asarray(Image.open(dest)))
        result=out['captures'][dest.name]=dict(image=d['image'],source=d['source'],method=d['wrapper'],
                            crop=box,packed=sha(dest),rejected=tag=='testb')
        if key.startswith('plateR'):result['sample']=round(np.asarray(im.crop(out['window'])).mean().item(),2)
(ev/'paint-test.json').write_text(json.dumps(out,indent=1)+'\n')
print({k:v['sample']for k,v in out['captures'].items()if 'sample'in v})
