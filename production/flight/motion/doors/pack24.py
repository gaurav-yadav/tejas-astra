"""Archive the two short windows from the 24 main-cover review.
Use project Python with Pillow and NumPy. Lossless WebP keeps faint joins
readable when paused. The image probe is only an aid to finding a frame.
"""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=Path('.research/mac-visual-r24/shots/bays')
out=Path('production/evidence/mac-doors-24')
(out/'frames').mkdir(exist_ok=True,parents=True)
cap=Path(__file__).with_name('capture24.py')
shot=cap.parent.parent/'capture.py'
before=out.parent/'mac-visual-r24'
study=load(before/'study.json')
digest=study['sha256']
assert sha(before/study['file'])==load(before/'reopen.json')['sha256']==digest
stops={'lit':[302,306,312,337],'return':[469,494,500,504]}
timing=[*range(295,316),*range(491,512)]
near=['valley','valleyAlt']
record={};sample={};poses={};cameras={};lights={}
for lens,frames in {**dict.fromkeys(near,timing),**stops}.items():
    for f in frames:
        code=f'{lens}-{f:04d}'
        loc=source/(code+'.png')
        info=load(loc.with_suffix('.json'))
        assert info['source']==digest and info['image']==sha(loc)and info['frame']==f
        assert info['lens']==lens and info['size']==[864,486]and not info['tanks']
        assert info['samples']==5 and info['wrapper']==sha(cap)and info['capture']==sha(shot)
        assert set(info['ctrl'])=={'MainSupport_L','MainSupport_R','MainLeaf_L','MainLeaf_R'}
        assert poses.setdefault(f,info['ctrl'])==info['ctrl']
        sun=info['sun']
        assert lights.setdefault(info['studio'],sun)==sun
        setup={k:info[k]for k in ('transform','projection','span')}
        assert cameras.setdefault(lens,setup)==setup
        with Image.open(loc)as im:
            assert im.size==(864,486)
            rgb=im.convert('RGB')
        dest=out/'frames'/(code+'.webp')
        rgb.save(dest,'WEBP',lossless=True,method=4)
        with Image.open(dest)as pic:assert pic.convert('RGB').tobytes()==rgb.tobytes()
        record[code]=dict(png=info['image'],webp=sha(dest),studio=info['studio'],view=lens,frame=f)
        if lens in near:
            luma=np.array(rgb.convert('L'))
            sample[code]=[float(np.median(np.count_nonzero(luma[108:160,j-10:j+11]<38,axis=0)))for j in (342,521)]
assert len(record)==92 and len(sample)==84 and len(lights)==2
assert cameras['valley']==cameras['valleyAlt']
assert poses[314]==poses[315]==poses[491]
data=dict(aircraft=digest,capture=sha(shot),script=sha(cap),pack=sha(__file__),
    close=timing,wide=stops,frames=record,cameras=cameras,lighting=lights,
    note='Both near views have the same transform and controller matrices at a given frame. Controller records are root-relative. The two timeline windows have different easing.',
    probe=dict(note='For each half of the picture, take the median count of very dark pixels per column on the straight top edge. This is a contrast locator. The aperture can move outside the region. Zero does not prove closure.',
        x_centres=[342,521],columns=21,rows_inclusive=[108,159],below_luma_8bit=38,counts=sample),
    transforms=poses)
(out/'captures.json').write_text(json.dumps(data,indent=1)+'\n')
for f in [295,299,302,306,310,312,315,491,494,500,504,508,511]:
    print(f,*(sample[f'{k}-{f:04d}']for k in near))
print('Checked',len(record),'lossless RGB views')
