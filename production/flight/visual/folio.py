"""Bind local images to a self-contained comparison page, with a matching exposure check."""
from pathlib import Path
import json,hashlib,os,html
from PIL import Image
ROOT=Path.cwd()
EV=ROOT/'production/evidence'
REF=ROOT/'References'
V=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def ref(path,label,crop=None,fit=False,source=None):
    return dict(file=REF/path,label=label,crop=crop,fit=fit,source=source or REF/path.split('/')[0]/'README.md')
class Folio:
    def __init__(self,code,chapter):
        self.code=code
        self.base=EV/('mac-visual-r'+code)
        self.doc=read(self.base/'study.json')
        self.parent=ROOT/self.doc['direct_parent']
        self.prior=self.parent.parent.name[-2:]
        self.meta=dict(code=code,chapter=chapter,blend=self.doc['file'],digest=self.doc['sha256'],
            before='Visual '+self.prior,after='Visual '+code,sources='../../../References/Finish-19/README.md')
        self.items=[]
        self.versions={}
        self.cameras={}
        self.seen={}
        self.evidence={}
        assert digest(self.base/self.meta['blend'])==self.meta['digest'] and digest(self.parent)==self.doc['direct_parent_sha256']
        for tag,path,sha in [(self.prior,self.parent.parent,self.doc['direct_parent_sha256']),(code,self.base,self.doc['sha256'])]:
            for folder in set([self.base/('v'+tag),path/('v'+tag)]):
                for p in folder.glob('*.json'):
                    record=read(p)
                    if 'photos' not in record:continue
                    assert record['sha256']==sha
                    for key,v in record['photos'].items():self.cameras[folder/key]=(v,p)
    def local(self,p):return os.path.relpath(p,self.base)
    def image(self,p,crop=None):
        if p not in self.seen:
            with Image.open(p) as im:
                self.seen[p]=im.size
                im.verify()
        w,h=self.seen[p]
        if crop:
            x,y,a,b=crop
            assert min(x,y)>=0 and a>0 and b>0 and x+a<=w+.5 and y+b<=h+.5,(p,(w,h),crop)
        return dict(url=self.local(p),crop=crop)
    def shot(self,name,tag,crop=None):
        path=self.base/('v'+tag)/name
        if not path.exists() and tag==self.prior:path=self.parent.parent/('v'+tag)/name
        info,src=self.cameras[path]
        img=self.image(path,crop)
        if img['url'] not in self.evidence:
            assert digest(path)==info['sha256'] and self.seen[path]==tuple(info['recipe']['resolution'])
            self.evidence[img['url']]=dict(sha256=info['sha256'],recipe=self.local(src))
        return img,info['recipe']
    def add(self,group,key,title,heading,note,limit,photo=None,marks=None,shot=None,lights='day',crop=None,start=None,single=False):
        assert all(a['id']!=key for a in self.items) and len(key)>0
        pairs={}
        for light in lights.split():
            name=(shot or key)+'-'+light+'.png'
            right,recipe=self.shot(name,self.code,crop)
            left=None
            if not single:
                left,old=self.shot(name,self.prior,crop)
                differences=[k for k,v in old.items()if recipe.get(k)!=v]
                assert not differences,(key,differences)
            pairs[light]=dict(before=left,after=right,pose='Frame '+str(recipe['frame']))
        pic=None
        if photo:
            assert photo['source'].exists(),photo['source']
            pic=dict(**self.image(photo['file'],photo['crop']),label=photo['label'],source=self.local(photo['source']),fit=photo['fit'])
            if photo['fit']:
                w,h=(pic['crop'] or [0,0,*self.seen[photo['file']]])[2:]
                a,b=(crop or [0,0,*recipe['resolution']])[2:]
                assert abs((w/h)/(a/b)-1)<.004,(key,w/h,a/b)
        if marks:
            assert pic and all(len(m)==5 and all(v is None or 0<v<100 for v in m[1:])for m in marks)
        self.items.append(dict(group=group,id=key,title=title,heading=heading,note=note,limit=limit,
            reference=pic,marks=marks,pairs=pairs,start=start or ('reference' if pic else 'after' if single else 'pair')))
    def write(self,folder=None):
        folder=folder or self.base
        data=dict(**self.meta,items=self.items)
        template=(V/'folio.html').read_text()
        book=template.replace('__TITLE__',html.escape('Tejas Mk1 · '+data['chapter'])).replace('__DATA__',json.dumps(data,ensure_ascii=False).replace('</','<\\/'))
        (folder/'review.html').write_text(book)
        record=dict(file=data['blend'],sha256=data['digest'],parent=self.doc['direct_parent_sha256'],
           page=digest(folder/'review.html'),pairs=sum(bool(p['before'])for i in self.items for p in i['pairs'].values()),
           views=len(self.items),photos=sum(bool(i['reference'])for i in self.items),
           overlay_views=sum(bool(i['reference']and i['reference']['fit'])for i in self.items),
           note='Independent comparison lenses are estimates. Matched renders share the recorded camera, frame and lighting parameters. The range comparison is a visual tool. Marks are selected by eye in the display crop.',art=self.evidence)
        (folder/'pictures.json').write_text(json.dumps(record,indent=1)+'\n')
        print('Saved',len(self.items),'views',record['pairs'],'pairs',record['photos'],'photo comparisons',len(self.evidence),'stills')
