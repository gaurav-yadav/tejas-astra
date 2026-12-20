"""Package a pair of the low divider checks as a self-contained local
viewer. The shaded plates remain unaltered. The switchable colour layer
is a first-surface diagnostic at half width and height.
"""
import json,sys,hashlib,itertools
from pathlib import Path
from collections import Counter
from PIL import Image
here=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
base=Path('production/evidence')
a,b=map(int,sys.argv[1:])
assert a+1==b
dest=base/f'mac-visual-r{b}'
images=dest/'tip'
images.mkdir(exist_ok=True)
result={}
checks={}
for num in (a,b):
    folder=base/f'mac-visual-r{num}'
    meta=read(folder/'study.json')
    assert H(folder/meta['file'])==meta['sha256']==read(folder/'reopen.json')['sha256']
    if num==b:assert meta['direct_parent_sha256']==result[a]['hash']
    data=Path('.research')/folder.name/'shots/trace'
    caps=result[num]=dict(hash=meta['sha256'],sides={})
    for side in 'RL':
        sheet=read(data/(side+'.json'))
        assert sheet['source']==meta['sha256'] and sheet['script']==H(here/'trace.py')
        assert sheet['base']==H(here.parents[2]/'motion/capture.py')
        assert sheet['step']==2 and sheet['size']==[640,480]and sheet['frame']==1
        assert sheet['side']==side and len(sheet['rows'])==240
        assert all(len(row)==320 for row in sheet['rows'])
        pair={k:v for k,v in sheet.items()if k not in ('source','names','images','rows')}
        assert pair==checks.setdefault(side,pair)
        names=sheet['names']
        assert 'outside'not in names,names
        trace=[]
        counts=Counter()
        for row in sheet['rows']:
            counts.update(names[k]for k in row)
            trace.append([[k,len(list(v))]for k,v in itertools.groupby(row)])
        assert sum(counts.values())==76800
        for light,p in sheet['images'].items():
            pic=data/(side+'-'+light+'.png')
            assert H(pic)==p['image']
            target=images/f'{num}-{side}-{light}.webp'
            with Image.open(pic)as im:
                assert im.mode=='RGB'and list(im.size)==sheet['size']
                if not target.exists():im.save(target,method=4,lossless=True)
                with Image.open(target)as packed:assert packed.convert('RGB').tobytes()==im.tobytes()
            p.update(path='tip/'+target.name,sha=H(target))
        caps['sides'][side]=dict(names=names,rows=trace,counts=counts,images=sheet['images'])
        print(num,side,'visible shade',counts['SM_TJ_ShoulderShade_'+side])
page=here/'tip.html.in'
record=dict(before=a,after=b,cameras=checks,versions=result,packer=H(Path(__file__)),page=H(page))
(dest/'trace.js').write_text('const check='+json.dumps(record,separators=(',',':'))+';\n')
(dest/'tip.html').write_text(page.read_text().replace('@NUM@',str(b)))
