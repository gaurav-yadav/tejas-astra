"""Bind a verified, single Blender version to its matched light and pose comparisons."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from folio import *
from proportions import report
names={'day':'Daylight','shade':'Shade','sunset':'Low sun','dusk':'Twilight','night':'Apron lights'}
class LightBook(Folio):
    def __init__(self):
        super().__init__('07','07 · Late light and poses')
        self.meta.update(before='Daylight',after='Test light',sources='../../../References/Finish-19d/README.md')
        self.photo_sources={}
        for file,sha in self.doc['recipes'].items():
            assert digest(ROOT/file)==sha,file
        self.names=[]
    def expose(self,key,kind):
        src=key+'-'+kind+'.png'
        self.names.append(src)
        img,recipe=self.shot(src,'06')
        assert recipe['light']==kind
        img['label']=names[kind]+' · 06'
        return img,recipe
    def light(self,group,key,name,heading,note,limit,lights='sunset night',photo=None,marks=None,shot=None,start=None,identity=None):
        assert all(a['id']!=key for a in self.items)
        pairs={}
        left,day=self.expose(shot or key,'day')
        if not lights:lights='day'
        for kind in lights.split():
            right,record=self.expose(shot or key,kind) if kind!='day' else (left,day)
            for prop in ['frame','transform','resolution','clip_start','type','span','lens_mm','shift','exposure','look','optional_pair','sweep','world']:
                assert record.get(prop)==day.get(prop),(key,kind,prop,record.get(prop),day.get(prop))
            pairs[kind]=dict(before=left if kind!='day' else None,after=right,pose='Frame '+str(day['frame']))
        pic=None
        if photo:
            assert photo['source'].exists()
            pic=dict(**self.image(photo['file'],photo['crop']),label=photo['label'],source=self.local(photo['source']),fit=photo['fit'])
            if pic['fit']:
                w,h=(pic['crop'] or [0,0,*self.seen[photo['file']]])[2:]
                a,b=day['resolution']
                assert abs((w/h)/(a/b)-1)<.004,(key,w/h,a/b)
            self.photo_sources[pic['url']]=digest(photo['file'])
        if marks:assert pic and all(len(m)==5 and all(z is None or 0<z<100 for z in m[1:])for m in marks),key
        self.items.append(dict(group=group,id=identity or key,title=name,heading=heading,note=note,limit=limit,
            pairs=pairs,reference=pic,marks=marks,photoLight=lights.split()[0],
            start=start or ('reference' if pic else 'pair')))
    def write(self):
        super().write()
        page=self.base/'review.html'
        s=page.read_text().replace('1 / 2 Versions','1 / 2 Lighting').replace("dusk:'Low light'","dusk:'Twilight'")
        s=s.replace("l===(v.photoLight||'day')","(v.photoLight || l==='day')")
        s=s.replace("pane(book.before+'  ←   →  '+book.after","pane(book.before+'  ←   →  '+from.after.label")
        s=s.replace("←   →  '+book.after+' · approximate","←   →  '+from.after.label+' · approximate")
        page.write_text(s)
        p=self.base/'pictures.json'; record=read(p)
        record.update(page=digest(page),note='Single saved visual 06 model. Daylight against the selected light, with the same pose, camera, crop and exposure. Existing lamp poses retained. No new light animation. Photo alignment is estimated. Each reference is local and unchanged.',refs=self.photo_sources)
        (self.base/'pictures.json').write_text(json.dumps(record,indent=1)+'\n')

def guide_plate(k):
    parent=EV/'P5-r04'
    info=json.JSONDecoder().raw_decode((parent/'review.html').read_text().split('const data=')[1])[0]['photo']
    entry=next(v for v in info if v['key']==k)
    zoom=entry['original'][0]/entry['image'][2]
    crop=[b*zoom for b in entry['box']]
    path=entry['ref'].split('/References/')[1]
    return ref(path,entry['label'],crop,True,source=ROOT/'Tejas-Mk1-photo-guide.html'if 'AviationWall' in path else None)
def marks(key,labels):
    rec=read(EV/'mac-visual-r07/registration.json')['views'][key]
    x,y,w,h=rec['crop_xywh']
    def locate(k):
        a,b=rec['points'][k]
        u,v=rec['errors_render_minus_photo'][k]
        return [round(z,2)for l,m in ((a,b),(a+u,b+v)) for z in ((l-x)*100/w,(m-y)*100/h)]
    return [[title,*locate(t)]for t,title in labels]
def scaled(key,labels):
    record=report()['cases'][key]; w,h=record['grid']
    def readout(k,which):
        x,y=record[which]['positions'][k]
        return [round(x*100/w,2),round(y*100/h,2)]
    return [[title,*readout(k,'ref'),*readout(k,'art')]for k,title in labels]
def evening_plate(key,caption):
    reg=read(EV/'mac-visual-r07/registration.json')['views'][key]
    return ref('Finish-19d/'+reg['file'],caption,reg['crop_xywh'],True)
