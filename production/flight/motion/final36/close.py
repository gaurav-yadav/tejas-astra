"""Package the wheel and door inspections for local offline viewing.
Run from project root with project Python -B after turn36 and edge36.
Images are unmodified RGB crops or alternate views of the model.
"""
from pathlib import Path
from PIL import Image
from math import pi,isclose
from collections import Counter
import json,hashlib
from record import RAW,TEMP,OUT,HERE,DIGEST,inspect,read,save,sha
raw=TEMP/'turn'
out=OUT/'close'
out.mkdir(exist_ok=True)
index=dict(source=DIGEST,script=sha(__file__),crops={},wheels={},seam={},cross={})
review=dict(wheels={},edge={},cross={})
def store(key,im):
    path=out/(key+'.webp')
    if not path.exists():im.save(path,lossless=True,method=1)
    with Image.open(path)as disk:
        decoded=disk.convert('RGB')
    assert im.tobytes()==decoded.tobytes()
    rel=str(path.relative_to(OUT))
    index['crops'][rel]=dict(size=im.size,sha256=sha(path))
    return rel,decoded
def wheel(track,x,y):
    p=raw/('turn-'+track+'.json')
    q=read(p)
    assert q['source']==DIGEST and q['track']==track and q['script']==sha(HERE/'turn36.py')
    ref={k:v for k,v in q.items() if k!='rows'}
    index['wheels'][track]=ref
    ref.update(crop=[x,y,400,400],tiles=[8,4],data=sha(p),frames={})
    panel=review['wheels'][track]=dict(files=[],rows=[])
    visible=Counter()
    rows=q['rows']
    assert list(map(int,rows))==list(range(145,241))
    for first in (145,177,209):
        grid=Image.new('RGB',(3200,1600))
        for j in range(32):
            f=first+j
            src,meta=inspect(track,f)
            v=rows[str(f)]
            assert meta['image']==v['source_png']and v['camera']==sha(src.with_suffix('.json'))
            assert v['floor']==meta['travel']
            turns=v['wheel_rad']/(2*pi)
            # These are separately interpolated Blender floats. Allow a few
            # single-precision units at the size of the angle being tested.
            expected=meta['angle']*(1 if track=='paired'else 1.875)
            assert isclose(v['wheel_rad'],expected,abs_tol=1.e-6,rel_tol=4.e-7)
            pos=(400*(j%8),400*(j//8))
            crop=Image.open(src).convert('RGB').crop((x,y,x+400,y+400))
            grid.paste(crop,pos)
            pts={}
            for a,b in v['points'].items():
                u,w=b['xy'][0]-x,b['xy'][1]-y
                assert 9<u<391 and 9<w<391
                visible[a]+=int(b['clear'])
                pts[a]=[round(u,3),round(w,3),b['clear'],b['first']]
            panel['rows'].append([round(turns,6),pts])
            ref['frames'][f]=dict(png=meta['image'],camera=v['camera'],radians=v['wheel_rad'],
                tile=j,crop_rgb=hashlib.sha256(crop.tobytes()).hexdigest())
        name,im=store(f'{track}-{first}',grid)
        panel['files'].append(name)
        for j in range(32):
            a,b=j%8*400,j//8*400
            record=ref['frames'][first+j]
            record['sheet']=name
            assert hashlib.sha256(im.crop((a,b,a+400,b+400)).tobytes()).hexdigest()==record['crop_rgb']
    ref['clear']=dict(visible)
    print(track,'rays',dict(visible),'turns',turns,flush=True)
wheel('paired',431,300)
wheel('detail',422,302)
def door(f):
    p=raw/f'edge-{f:04}.json'
    v=read(p)
    src,meta=inspect('detail',f)
    assert v['source']==DIGEST and v['frame']==f and v['script']==sha(HERE/'edge36.py')
    assert v['image']==meta['image']and v['world']==meta['world_camera']and v['span']==meta['span']
    counts=Counter()
    assert len(v['columns'])==475
    for k,(y0,groups)in enumerate(v['columns']):
        assert 151<=y0 and y0+46<=364 and sum(n for i,n in groups)==46
        for i,n in groups:counts[v['names'][i]]+=n
    assert counts==v['totals']and 'Beyond local window'not in counts
    checks=[]
    for x,y in [(646,217),(603,224),(451,260)]:
        y0,runs=v['columns'][x-v['x']]
        hit=[v['names'][i]for i,n in runs for _ in range(n)][y-y0]
        if x==646 and f in (310,315,319):assert hit=='SM_TJ_NoseBand1'
        if x==603 and f in (310,315):assert hit=='SM_TJ_FrontLeg'
        if x==451 and f==310:assert hit=='SM_TJ_NoseBand4'
        checks.append([x,y,hit])
    box=(356,151,914,364)
    img=Image.open(src).convert('RGB').crop(box)
    dest,_=store('leaf-'+str(f),img)
    review['edge'][f]=dict(file=dest,first=v['x'],names=v['names'],lines=v['columns'])
    index['seam'][f]=dict(box=box,frame=f,file=dest,png=v['image'],meta=sha(src.with_suffix('.json')),
        trace=sha(p),script=v['script'],totals=counts,checks=checks)
    if f not in (310,319,324,337):return
    index['cross'][f]={};review['cross'][f]={}
    for lens in ('caseL','under'):
        src=RAW/'seam36'/f'{lens}-{f:04}.png'
        d=read(src.with_suffix('.json'))
        assert d['source']==DIGEST and d['image']==sha(src)and d['frame']==f
        assert d['lens']==lens and d['anchor']=='body'and not d['tanks']
        assert d['wrapper']==sha(HERE.parents[1]/'visual/r28/review/near.py')
        path,_=store(f'{lens}-{f}',Image.open(src).convert('RGB'))
        review['cross'][f][lens]=path
        index['cross'][f][lens]=dict(file=path,record=d)
for f in (304,310,315,319,324,329,334,337):door(f)
target=OUT/'close.js'
target.write_text('const closeup='+json.dumps(review,ensure_ascii=False,separators=(',',':'))+';\n')
index['lookup']=sha(target)
save(OUT/'close-captures.json',index)
print(len(index['crops']),'files, RGB comparison passed')
