"""Screen for the observed black-pane failure, keeping the failed images in scratch only.
A dark pixel count alone cannot establish quality. Read alongside the two motion reviews.
"""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
path=Path.cwd()/'production/evidence/mac-visual-r12'
source=json.loads((path/'study.json').read_text())['sha256']
base=Path.cwd()/'.research/mac-visual-r12/shots'
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()


def check(tag,name,f):
    p=base/tag/f'{name}-{f:04d}.png'
    m=json.loads(p.with_suffix('.json').read_text())
    assert m['source']==source and m['image']==sha(p)
    with Image.open(p) as im:
        rgb=np.array(im.convert('RGB'))
    return int((rgb.max(axis=2)<5).sum())


def summary(tag,name):
    series=[check(tag,name,f)for f in range(25,146)]
    return dict(frames=len(series),range=[min(series),max(series)],
                frame_50=series[25],frame_51=series[26],
                jump=max(abs(a-b)for a,b in zip(series,series[1:])))


report=dict(source=source,script=sha(__file__),
            criterion='Pixels with all sRGB channels less than 5 in uncompressed input.',
            rejected=summary('outer','hingeR'),right=summary('clean','hingeR'),left=summary('film','A'),
            retest={f:check('retest','hingeR',f) for f in (1,50,51,73,121,145)})
print(report)
assert report['rejected']['frame_51']>10000
# Ordinary dark structures differ by view, especially at the seat and under the arch.
# Check each view against the observed failure's area change instead of sharing a
# fixed black-pixel ceiling between two different cameras.
failure=report['rejected']['jump']
assert all(report[k]['jump']<failure*.05 and report[k]['range'][1]<failure*.25 for k in ('left','right'))
assert report['right']['frame_51']==report['retest'][51]
assert max(report['retest'].values())<failure*.25
(path/'glass-check.json').write_text(json.dumps(report,indent=1)+'\n')
