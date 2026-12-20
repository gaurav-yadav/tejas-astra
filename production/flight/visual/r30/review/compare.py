"""Matched r29 and r30 proof. No photo is used to infer the width of
a hidden edge. Keep the normal, grazing, folded and moving examples."""
from pathlib import Path
import hashlib,json
from PIL import Image
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_text())
here=Path(__file__).resolve().parent
base=Path('production/evidence')
dest=base/'mac-visual-r30'
out=dest/'views'
out.mkdir(exist_ok=True)
names=['plan-0337','bays-0337','detail-0337','under-0337','joinedLRake-0337','joinedRRake-0337',
       'edgeL-0001','edgeL-0309','edgeL-0324','edgeR-0289','edgeR-0482','edgeR-0497']
records={}
cameras={}
sources={}
for n in (29,30):
    name=f'mac-visual-r{n}'
    home=base/name
    study=read(home/'study.json')
    sources[n]=sha(home/study['file'])
    assert sources[n]==study['sha256']==read(home/'reopen.json')['sha256']
    if n==30:assert study['direct_parent_sha256']==sources[29]
    raw=Path('.research')/name/'shots/seamsa'
    for stem in names:
        photo=raw/(stem+'.png')
        rec=read(photo.with_suffix('.json'))
        view,frame=stem.split('-')
        assert rec['frame']==int(frame) and rec['lens']==view.removesuffix('Rake')
        assert rec['image']==sha(photo) and rec['source']==sources[n]
        script=here.parents[1]/'r28/review/belly.py'if 'Rake'in stem else here/'under.py'
        assert rec['wrapper']==sha(script) and rec['capture']==sha(here.parents[2]/'motion/capture.py')
        assert rec['projection']=='ORTHO' and rec['anchor']=='body'
        assert rec['size']==[1056,594]and rec['samples']==5
        assert not rec['tanks']and rec['light']==('rake'if 'Rake'in stem else 'day')
        match={k:v for k,v in rec.items()if k not in ('source','image')}
        assert match==cameras.setdefault(stem,match)
        target=out/f'{n}-{stem}.webp'
        with Image.open(photo)as im:
            assert list(im.size)==rec['size'] and im.mode=='RGB'
            if not target.exists():im.save(target,method=4,lossless=True)
            with Image.open(target)as copy:assert im.tobytes()==copy.convert('RGB').tobytes()
        records[target.name]=dict(image=rec['image'],source=sources[n],sha256=sha(target))
(dest/'captures.json').write_text(json.dumps(dict(sources=sources,cameras=cameras,images=records,pack=sha(__file__),
    limit='Both aircraft use the same projection, pose and light. These are model-to-model comparisons. No real gap width is asserted.'),indent=1)+'\n')
print(len(cameras),'camera pairs',len(records),'renders')
