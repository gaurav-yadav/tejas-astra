"""Make the one-to-one comparison and project the saved view samples
onto the original camera images. All source photos remain local links.
"""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image
import locate
here=Path(__file__).resolve().parent
ev=Path('production/evidence')
dest=ev/'mac-visual-r45'
(dest/'views').mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
def output(p,label,data):
    p.write_text(label+'='+json.dumps(data,indent=1,ensure_ascii=False)+';\n')
studies={};views={};captures={}
for n in [44,45]:
    folder=ev/f'mac-visual-r{n}'
    s=read(folder/'study.json')
    assert sha(folder/s['file'])==s['sha256']==read(folder/'reopen.json')['sha256']
    assert all(sha(p)==h for p,h in s['scripts'].items())
    studies[n]=s['sha256']
assert studies[44]==s['direct_parent_sha256']
labels=dict(a1='IAF · A1',a2='IAF · A2',a3='IAF · A3',vacant='DDR · vacant')
records=read(dest/'shroud-check.json')
assert records['after']['source']==studies[45]and records['before']['source']==studies[44]
assert records['after']['code']==sha(here/'check.py')
names="a3Sun vacantSun a3 vacant brow ridge glass forward a1 a2 barrel portSun starSun shoulderL shoulderR under low high left right panel level-eye pilotDim open landing".split()
def compare(key):
    pair=[];result={};detailed=[]
    for n,h in studies.items():
        folder=Path(f'.research/mac-visual-r{n}/shots')/('raised45' if key=='high' else 'final45')
        path,=folder.glob(key+'-*.json')
        img=path.with_suffix('.png')
        d=read(path)
        assert d['source']==h and d['image']==sha(img)
        assert d['capture']==sha(here/('raised.py' if key=='high' else 'see.py')) and d['base']==sha(here.parents[2]/'motion/capture.py')
        assert d['calibration']==sha(here/'locate.py') and d['eyes']==sha(here.parents[2]/'cockpit/views.py')
        assert d['projection']=='PERSP'and d['lens']==key and d['samples']==10
        assert d['size']==([960,840]if 'photo'in d else [960,540])
        pair.append({x:y for x,y in d.items()if x not in ('image','source','outer_ring_px')})
        destfile=f'views/{n}-{key}.webp'
        p=Image.open(img).convert('RGB')
        assert list(p.size)==d['size']
        if not (dest/destfile).exists():p.save(dest/destfile,lossless=True,method=1)
        assert Image.open(dest/destfile).convert('RGB').tobytes()==p.tobytes()
        captures[destfile]=dict(sha256=sha(dest/destfile),source=h,render=d,png=str(img))
        result.update(frame=d['frame'],size=d['size']);result[n]=destfile
        if 'photo'in d:
            name=key.removesuffix('Sun')
            photo=d['photo'];crop=d['crop']
            assert d['photo_digest']==sha(photo)
            assert list(Image.open(photo).size)==d['fit']['native']
            assert d['fit']['photo']==Path(photo).name
            assert max(d['fit']['holdout']['errors_px'])<6.1 and d['transfer_px']<.014
            trace=np.array(d['outer_ring_px'])
            span=lambda a,b:round(float(abs(trace[a,0]-trace[b,0])),2)
            detailed.append(dict(outer=span(6,36),upper_turn=span(18,24),crest=span(19,23),
                                 top_middle=trace[21].tolist()))
            result['local']=dict(path='../../../'+photo,label=labels[name],crop=crop,
                                 size=d['fit']['native'],digest=sha(photo))
    assert pair[0]==pair[1],key
    if detailed:result['projection']=detailed
    return result

# Project cell borders, including the endpoints of every affected run.
# First test every centre against the primed camera and recorded eye.
def region(key,name):
    d=captures[views[key][45]]['render']
    assert d['shift']==[0.,0.]and d['frame']==373
    xform=np.array(d['transform'])
    eye=xform[:3,3]
    a,b=(records[q]['samples'][name]for q in ['before','after'])
    assert np.linalg.norm(eye-np.array(b['eye']))<.000002
    width,height=records['after']['shape']
    v=np.array(records['after']['screen'])
    bottom=(v[0]+v[1])*.5;top=(v[3]+v[4])*.5
    def point(x,y):
        p=bottom+(top-bottom)*(y/height)+[0.,.140*(.5-x/width),0.]
        u=(p-eye)@xform[:3,:3]
        assert u[2]<-.1
        return (u[:2]/(-u[2])*[1.,-1.]*d['size'][0]*d['lens_mm']/36+np.array(d['size'])*.5).round(3).tolist()
    def band(x0,x1,y0,y1):
        return [point(x0,y0),point(x1,y0),point(x1,y1),point(x0,y1)]
    mask={t:[] for t in ['kept','added','lost']}
    count={t:0 for t in mask}
    import itertools
    for y,(old,new)in enumerate(zip(a['rows'],b['rows'])):
        def kind(u,v):
            if v!='.':return 'kept'if u!='.'else 'added'
            return 'lost'if u!='.'else ''
        pos=0
        for part,g in itertools.groupby(kind(u,v)for u,v in zip(old,new)):
            end=pos+sum(1 for _ in g)
            if part:
                mask[part].append(band(pos,end,y,y+1))
                count[part]+=end-pos
            pos=end
        assert pos==width
    assert count['kept']+count['added']==b['count'] and count['kept']+count['lost']==a['count']
    base=np.array(band(0,width,0,23))
    x0,y0=base.min(axis=0);x1,y1=base.max(axis=0)
    span=(x1-x0)*1.28
    crop=[round((x0+x1-span)/2),round((y0+y1-span*.5625)/2),round(span),round(span*.5625)]
    assert crop[0]>0 and crop[1]>=0 and crop[0]+crop[2]<d['size'][0] and crop[1]+crop[3]<=d['size'][1]
    return dict(key=key,eye=b['eye'],shape=[width,height],area=band(0,width,0,height),mask=mask,
        total=records['difference'][name],crop=crop,samples=width*height)
if __name__=='__main__':
    for k in names:views[k]=compare(k)
    assert len(views)==25 and len(captures)==50
    lenses={'centre':'forward','low':'low','high':'high','left':'left','right':'right'}
    rays={n:region(k,n)for n,k in lenses.items()}
    output(dest/'sight.js','const sight',rays)
    output(dest/'views.js','const views',views)
    manifest=dict(studies=studies,images=captures,main_capture=sha(here/'see.py'),script=sha(__file__),sight=sha(dest/'sight.js'),
        samples=sha(dest/'shroud-check.json'),method='Equal camera, light and pose. The projected ring belongs to the actual mesh in each file. Each saved WebP decoded to the source PNG RGB values.')
    (dest/'captures.json').write_text(json.dumps(manifest,indent=1)+'\n')
    print(len(captures),'images',list(views))
