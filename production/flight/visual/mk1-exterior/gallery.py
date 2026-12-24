"""Package only original saved-model views. Photo crops resolve locally."""
import hashlib,json,re,sys
from pathlib import Path
from PIL import Image,features
A=Path(__file__).resolve().parent
ROOT=A.parents[3]
D=ROOT/'production/evidence/mk1-exterior'
W=ROOT/'.research/mk1-exterior'
F=W/'proofs'
R=ROOT/'References/Mk1-fZs1dI_lHNo'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def encode(path,source):
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        with Image.open(source) as im:
            im.convert('RGB').save(path,'WEBP',quality=90,method=5,exact=True)
    with Image.open(path) as t,Image.open(source) as im:
        assert im.size==t.size
        t.verify()
    return sha(path)

def ref(spec):
    if not spec:return None
    key,ts,x,y,w,h,*links=spec
    name=('detail' if key.startswith('f') else 'frames')+'/'+key+'.jpg'
    if '/' in key:name=key
    src=(R/name).resolve()
    assert src.is_relative_to(ROOT/'References')
    with Image.open(src) as im:W0,H0=im.size
    assert 0<=x<x+w<=W0 and 0<=y<y+h<=H0,(x,y,w,h,W0,H0)
    if links:
        url,=links
        assert url.startswith("https://") and '/' in key
    else:
        m,t=ts.split(':')
        url='https://www.youtube.com/watch?v=fZs1dI_lHNo&t='+str(60*int(m)+int(float(t)))+'s'
    return dict(path='../../../'+str(src.relative_to(ROOT)),crop=[x,y,w,h],full=[W0,H0],label=ts,
                url=url)

def capture(series,key,sha256):
    src=F/series
    p=src/(key+'.png');d=read(p.with_suffix('.json'))
    assert d['source']==sha256 and d['image']==sha(p),(p,d['source'],sha256)
    return p,d

def build(config):
    c=read(config);ver=c['id'];prefix='const BOOK='
    assert re.fullmatch(r'[a-zA-Z0-9-]+',ver) and features.check('webp')
    # The shot evidence must come from the exact saved candidate.
    log=read(W/'tests'/(c['model']+'-summary.json'))
    old,new=log['parent'],log['saved']
    book=D/'editions.js'
    editions=json.loads(book.read_text().removeprefix(prefix).strip().rstrip(';'))if book.exists()else []
    group={k:c[k]for k in ('id','from','title','short')}
    group.update(sha=new,shots=[])
    views={}
    for shot in c['shots']:
        name,title,note,limit,spec=shot
        assert name not in views and re.fullmatch(r'[a-zA-Z0-9-]+',name)
        p,a=capture(c['before'],name,old)
        q,b=capture(c['after'],name,new)
        ignored=('model','seconds','image','script','source')
        setup={k:v for k,v in a.items()if k not in ignored}
        assert setup=={k:v for k,v in b.items()if k not in ignored},(p,q)
        version=lambda lab:D/'frames'/lab/(name+'.webp')
        o,n=version(c['from']),version(ver)
        assert not n.exists(),n
        if o.exists():
            # A later capture may reuse a view name with different settings,
            # PNG metadata or samples. Use this exact take for the new pair.
            prior=read(D/'log'/(c['from']+'.json'))
            raw=prior.get('shots',{}).get(name,{})
            if (prior['saved']!=old or raw.get('raw',[None,None])[1]!=a['image']
                    or raw.get('files',{}).get(str(o.relative_to(D)))!=sha(o)):
                o=D/'frames'/ver/('before-'+name+'.webp')
                assert not o.exists(),o
        paths=[str(x.relative_to(D)) for x in (o,n)]
        views[name]=dict(camera=setup,raw=[a['image'],b['image']],
                         capture_scripts=[a['script'],b['script']],
                         files=dict(zip(paths,[encode(o,p),encode(n,q)])))
        group['shots'].append(dict(id=name,title=title,note=note,limit=limit,ref=ref(spec),old=paths[0],now=paths[1],
                frame=a['frame'],pixels=a['pixels'],paired=a['paired'],
                light='Section' if name.startswith('section') else 'Grazing light'if '-rake' in name else 'Soft light'if '-shade' in name else 'Daylight'))
    editions=[group]+[b for b in editions if b['id']!=ver]
    log['shots']=views
    log['modules']=read(W/'models'/(c['model']+'.json'))['hashes']
    for f,h in log['modules'].items():assert sha(A/f)==h,f
    log['tests']={k:sha(A/k)for k in ('audit.py','verify.py','motion_test.py','interfaces.py')}
    (D/'log').mkdir(exist_ok=True)
    (D/'log'/(ver+'.json')).write_text(json.dumps(log,indent=1,ensure_ascii=False)+'\n')
    book.write_text(prefix+json.dumps(editions,ensure_ascii=False,indent=1)+';\n')
    print(ver,len(views),'matched pairs',new)
if __name__=='__main__':
    build(Path(sys.argv[1]))
