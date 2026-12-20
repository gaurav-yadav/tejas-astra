"""Check the decoded gear and test-card images. No source image changes. Writes only pixel-check.json.
Run after the return page and both card logs exist. This concerns repeatability,
not accuracy of any illustrated aircraft pose.
"""
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import json,hashlib
base=Path('production/evidence/mac-visual-r10')
old=base.parent/'mac-visual-r08'
def read(f): return json.loads(f.read_text())
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def measure(left,right):
    with Image.open(left) as a,Image.open(right) as b:
        assert a.size==b.size and a.mode==b.mode=='RGB'
        d=ImageChops.difference(a,b)
        red,green,blue=d.split()
        peak=ImageChops.lighter(ImageChops.lighter(red,green),blue).histogram()
        assert sum(peak)==a.width*a.height
        return dict(size=a.size,decoded_identical=not any(peak[1:]),
            mean_channel_difference=round(sum(ImageStat.Stat(d).mean)/3,6),
            largest_difference=max(i for i,v in enumerate(peak)if v),
            pixels_with_a_channel_differing_by_more_than_8=sum(peak[9:]))
study=read(base/'study.json')
assert sha(base/study['file'])==study['sha256']
gear=read(base/'return/pictures.json')
assert gear['sha256']==study['sha256']
report=dict(sha256=study['sha256'],script=sha(Path(__file__)),
    meaning='Decoded 8-bit RGB. The mean is over all pixels and colours. The count above eight is a descriptive check for outliers. Poses, visibility and labels still need visual inspection.',
    gear={},cards={})
for row in gear['matched']:
    names=[row['view']+'@'+str(row[k])+'-day.png' for k in ['raising','lowering']]
    for name in names:
        assert sha(base/'v10'/name)==gear['art']['../v10/'+name]['sha256']
    report['gear'][' / '.join(names)]=measure(*(base/'v10'/name for name in names))
for mode in ['day','shade']:
    a,b=[read(q/'cards'/(mode+'.json'))for q in [old,base]]
    assert b['sha256']==study['sha256']
    assert a['sha256']==read(old/'study.json')['sha256']
    for k,v in a['images'].items():
        w=b['images'][k]
        assert w['cards']==v['cards'] and w['labels']==v['labels']
        x,y=old/'cards'/v['file'],base/'cards'/w['file']
        assert sha(x)==v['sha256'] and sha(y)==w['sha256']
        report['cards'][w['file']]=measure(x,y)
for k,count in [('gear',26),('cards',12)]:
    p=report[k]
    assert len(p)==count
    print(k,len(p),'identical',sum(v['decoded_identical'] for v in p.values()),'max mean',max(v['mean_channel_difference']for v in p.values()),
          'max pixel',max(v['largest_difference']for v in p.values()),'max pixels > 8',max(v['pixels_with_a_channel_differing_by_more_than_8']for v in p.values()))
(base/'pixel-check.json').write_text(json.dumps(report,indent=1)+'\n')
