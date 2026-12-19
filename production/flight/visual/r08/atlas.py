"""Read-only evidence index for the visual review. Reuse a capture only if
its saved model, image digest and source camera record all match.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from folio import *
from PIL import Image
import math

class Index:
    def __init__(self):
        self.keys={}
    def scan(self,label,path,expected):
        for file in sorted(path.glob('*.json')):
            data=read(file)
            if not data.get('photos'):continue
            assert data['sha256']==expected,(file,data['sha256'])
            for name,value in data['photos'].items():
                if name.startswith(('contactL-','contactR-','aftTank','tankAft')):continue
                self.keys[label,name]=(file,value,expected)
    def images(self,indices,base):
        for (label,name),(record,info,art) in self.keys.items():
            if label in indices:yield label,name,record,info,art

def variant(k):return EV/('mac-visual-r'+k)
def study_sha(k):return read(variant(k)/'study.json')['sha256']

class Atlas(Folio):
    def __init__(self,code,chapter):
        super().__init__(code,chapter)
        self.active=(self.base/self.doc['file']).resolve().parent.name[-2:]
        self.meta.update(before='Earlier',after='Selected',sources='../../../References/Finish-19e/README.md')
        self.index=Index()
        for n in ['06','07','08']:self.index.scan('06',variant(n)/'v06',study_sha('06'))
        self.index.scan('02',variant('02')/'v02',study_sha('02'))
        self.index.scan('01',variant('01')/'v01',study_sha('01'))
        self.index.scan('start',variant('01')/'r04',read(EV/'mac-cockpit-r04/study.json')['sha256'])
        if self.active!='06':
            for folder in [variant(self.active),self.base]:
                self.index.scan(self.active,folder/('v'+self.active),self.meta['digest'])
        self.registry={i['id']:i for i in read(ROOT/'production/COMPONENT_REGISTRY.json')['components']if i['from']<=5}
        assert len(self.registry)==19
        self.by_group={k:[]for k in self.registry}
        self.matches=[]
        self.refsha={}
    def pick(self,n,light,label):
        name=n+'-'+light+'.png'
        file,info,version=self.index.keys[label,name]
        path=file.parent/name
        img=self.image(path)
        assert digest(path)==info['sha256'] and self.seen[path]==tuple(info['recipe']['resolution']),file
        self.evidence[img['url']]=dict(sha256=info['sha256'],recipe=self.local(file),model=version)
        img['label']=('Cockpit r04' if label=='start' else 'Visual '+label)+' · '+light
        return img,info['recipe']
    def card(self,mode,light):
        p=self.base/'cards'/(light+'.json')
        data=read(p)
        assert data['sha256']==self.meta['digest']
        rec=data['images'][mode]
        path=p.parent/rec['file']
        image=self.image(path)
        assert self.seen[path]==tuple(data['resolution']) and digest(path)==rec['sha256']
        self.evidence[image['url']]=dict(sha256=rec['sha256'],recipe=self.local(p),model=data['sha256'])
        image['label']='Test · '+mode+' · '+light
        return image,dict(frame=1,resolution=data['resolution'])
    def panel(self,area,key,title,heading,note,limit,groups='',*,shot=None,earlier=None,oldname=None,lights='day',photo=None,marks=None,card=None,start=None):
        assert not any(item['id']==key for item in self.items),key
        pairs={}
        for l in lights.split():
            right,view=self.card(card,l) if card else self.pick(shot or key,l,self.active)
            left=None
            if earlier:
                left,old=self.pick(oldname or shot or key,l,earlier)
                props=['frame','light','transform','type','span','lens_mm','exposure','look','lamps','world','background','optional_pair','sun','window']
                diff=[k for k in props if old.get(k)!=view.get(k)]
                assert not diff,(key,diff)
                w,h=view['resolution'];a,b=old['resolution']
                assert abs(w/h-a/b)<.004
                self.matches.append(dict(id=key,light=l,earlier=left['url'],current=right['url'],same_fields=props,source_size=[a,b],current_size=[w,h]))
            pairs[l]=dict(before=left,after=right,pose='Frame '+str(view['frame']))
        pic=None
        if photo:
            assert photo['source'].exists()
            pic=dict(**self.image(photo['file'],photo['crop']),label=photo['label'],source=self.local(photo['source']),fit=photo['fit'])
            if pic['fit']:
                w,h=(pic['crop']or[0,0,*self.seen[photo['file']]])[2:]
                a,b=view['resolution']
                assert abs(w/h-a/b)<.004,(key,w/h,a/b)
            self.refsha[pic['url']]=digest(photo['file'])
        if marks:assert pic and all(len(m)==5 and all(z is None or 0<z<100 for z in m[1:])for m in marks),key
        self.items.append(dict(group=area,id=key,title=title,heading=heading,note=note,limit=limit,pairs=pairs,
            marks=marks,reference=pic,photoLight=lights.split()[0],start=start or ('reference' if pic else 'pair' if earlier else 'after')))
        for topic in groups.split():self.by_group[topic].append(key)
    def write(self):
        assert all(self.by_group.values()),[k for k,v in self.by_group.items()if not v]
        super().write()
        path=self.base/'review.html'
        s=path.read_text().replace('let item,light,mode,pins=true,expanded=false;', 'let item,light,mode,pins=true,expanded=false,small=false;')
        s=s.replace('</style>','#stage.small .frame{max-width:320px!important}#stage.small .holder{background:#080e14;padding-block:14px}</style>')
        s=s.replace("if(one)button('extras','Fill width',expanded,()=>{expanded=!expanded;draw()},'expand');", """if(one)button('extras','Fill width',expanded,()=>{expanded=!expanded;small=false;draw()},'expand');
 button('extras','320 px',small,()=>{small=!small;expanded=false;draw()},'reduce');""")
        s=s.replace(" holder.style.setProperty('--n'", " if(small)holder.classList.add('small');\n holder.style.setProperty('--n'")
        s=s.replace("pane(book.before+'  ←   →  '+book.after","pane(from.before.label+'  ←   →  '+from.after.label")
        s=s.replace('1 / 2 Versions','1 / 2 Builds')
        path.write_text(s)
        p=self.base/'pictures.json';record=read(p)
        record.update(page=digest(path),matched=self.matches,references=self.refsha,
          note='The pairs share the listed camera, lighting and pose controls. Image sampling can differ. Use the 320 px option to assess visual hierarchy at reduced display size. This is not a game LOD or a performance check.')
        p.write_text(json.dumps(record,indent=1)+'\n')
        with (self.base/'coverage.json').open('w') as f:json.dump(dict(sha256=self.meta['digest'],views=self.by_group),f,indent=1)
