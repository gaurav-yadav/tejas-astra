"""Two local editions of the same saved 10 study. Run after all captures.
No media is embedded. Preserve the photo crop and the corresponding render crop.
"""
import sys
from pathlib import Path
src=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(src/'r08'),str(src/'r07'),str(src/'r09/review')]
from atlas import *
from profile_delta import profiles,new
from compare import guide_plate,evening_plate

class Review(Atlas):
    def __init__(self,title,brakes=False):
        super().__init__('10',title)
        self.is_brakes=brakes
        for loc in ['09','10']:
            self.index.scan('09',variant(loc)/'v09',study_sha('09'))
        self.index.scan('06',variant('09')/'v06',study_sha('06'))
        if brakes:self.base=self.base/'brakes'
        self.meta.update(blend=self.local(variant('10')/self.doc['file']),
            sources=self.local(REF/'Airbrakes-19/README.md'),
            before='Closed' if brakes else 'Earlier',after='Raised' if brakes else 'Visual 10')
    def recipe(self,u):
        return read(self.base/self.evidence[u]['recipe'])['photos'][Path(u).name]['recipe']
    def verify(self):
        for m in self.matches:
            x,y=self.recipe(m['earlier']),self.recipe(m['current'])
            keys=(set(x)&set(y))-{'samples','resolution'}
            diff={k:(x[k],y[k])for k in keys if x[k]!=y[k]}
            if 'angles'in m:
                assert x.get('air_brakes',0)==m['angles'][0] and y['air_brakes']==m['angles'][1]
                assert not (set(diff)-{'air_brakes'}),(m['id'],diff)
            else:
                assert not diff and not y['air_brakes'],(m['id'],diff)
            m.update(compared=sorted(keys),missing_in_one_record=sorted(set(x)^set(y)))
        for key,value in self.evidence.items():
            if value['model']!=self.meta['digest'] or 'cards/'in key:continue
            stored=read(self.base/value['recipe'])
            primary=digest(Path(__file__).with_name('capture.py'))
            if Path(key).name.startswith('detail'):
                assert stored['source_capture']==primary and stored['script']==digest(Path(__file__).with_name('insets.py'))
            else:assert stored['script']==primary
    def finish(self,note):
        self.verify()
        if self.is_brakes:
            Folio.write(self)
        else:
            super().write()
        loc=self.base/'review.html'
        s=loc.read_text()
        if self.is_brakes:
            s=s.replace('href="overview.png">Overview','href="../review.html">Whole aircraft')
            s=s.replace('href="review.md">Findings','href="../review.md#air-brake-evidence">Findings')
            s=s.replace('href="../../flight/','href="../../../flight/')
            s=s.replace('1 / 2 Versions','1 / 2 Poses')
            s=s.replace("pane(book.before+'  ←   →  '+book.after","pane(from.before.label+'  ←   →  '+from.after.label")
            s=s.replace('let item,light,mode,pins=true,expanded=false;', 'let item,light,mode,pins=false,expanded=false,small=false,detail=false;')
            s=s.replace('</style>','#stage.small .frame{max-width:320px!important}#stage.small .holder{background:#080e14;padding-block:14px}.pin{width:clamp(15px,1.6vw,28px)}</style>')
            s=s.replace("if(one)button('extras','Fill width',expanded,()=>{expanded=!expanded;draw()},'expand');", """if(one)button('extras','Fill width',expanded,()=>{expanded=!expanded;small=false;draw()},'expand');
 if(item.detail)button('extras','Tail crop',detail,()=>{detail=!detail;draw()},'detail');
 button('extras','320 px',small,()=>{small=!small;expanded=false;draw()},'reduce');""")
            s=s.replace(" holder.style.setProperty('--n'", " if(small)holder.classList.add('small');\n holder.style.setProperty('--n'")
            s=s.replace("const crop=source.crop||[0,0,img.naturalWidth,img.naturalHeight], [x,y,w,h]=crop;", """const crop=source.crop||[0,0,img.naturalWidth,img.naturalHeight];
  let [x,y,w,h]=crop;
  if(item.detail&&detail){
    const [a,b,c,d]=item.detail;
    x+=a*w;y+=b*h;w*=c;h*=d;
  }""")
            s=s.replace("const [x,y]=kind==='reference'?[rx,ry]:[ax,ay];if(x==null || y==null)return;", """let [x,y]=kind==='reference'?[rx,ry]:kind==='before'&&item.earlier_marks?item.earlier_marks[i].slice(3):[ax,ay];
    if(x==null||y==null)return;
    if(item.detail&&detail){
      const [a,b,c,d]=item.detail;x=(x-100*a)/c;y=(y-100*b)/d;
      if(x<0||x>100||y<0||y>100)return;
    }""")
            s=s.replace("for(const m of can)button('modes',modes[m],",
                "const names={...modes,before:from.first,after:from.last};for(const m of can)button('modes',names[m],")
            s=s.replace("if(marked&&pins)item.marks.forEach(([text],i)=>{","""if(marked&&pins)item.marks.forEach(([text],i)=>{
    if(item.detail&&detail&&![...holder.querySelectorAll('.pin')].some(p=>p.title===text))return;""")
        else:
            s=s.replace('<nav><a href="overview.png">','<nav><a href="brakes/review.html#r21/day/reference">Air brakes</a><a href="return/review.html#downR306/day/pair">Gear return</a><a href="overview.png">')
        s=s.replace("←   →  '+book.after+' · approximate","←   →  '+from.after.label+' · approximate")
        s=s.replace("img.onerror=()=>{by('alert').textContent='Missing comparison file '+source.url};","""img.onerror=()=>{
  if(!frame.isConnected)return;
  if(kind==='reference'&&item.reference?.url===source.url){
    item.offline=item.reference.source;item.reference=null;go(item.id,light,'pair');
  }else by('alert').textContent='Missing comparison file '+source.url
 };""")
        s=s.replace("by('source').href=(ref&&ref.source)||book.sources;", """by('source').href=(ref&&ref.source)||item.offline||book.sources;
 if(item.offline)by('alert').textContent='Original photo on the research Mac. The rendered comparisons are available here.';""")
        loc.write_text(s)
        p=self.base/'pictures.json'
        info=read(p)
        info.update(page=digest(loc),matched=self.matches,references=self.refsha,note=note)
        p.write_text(json.dumps(info,indent=1)+'\n')
