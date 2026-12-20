"""Pair only exact same-lens, same-light comparison renders. Reference images
stay where they are, opened through relative links on the research Mac.
"""
from pathlib import Path
from PIL import Image
import json,hashlib,sys
base=Path('production/evidence')
here=Path(__file__).resolve().parent
ev=base/'mac-visual-r18'
out=ev/'views';out.mkdir(exist_ok=True)
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
staging='--preview'in sys.argv
sources={};entries={};cameras={};links={};images={}
binpath=Path('production/flight/motion/capture.py')
tags={'oblique':('poses','posesc'),'register':('fit','fitc'),
      'eyes':('skylight','insidec'),'sky':('prior','outerc')}
for i,version in enumerate((17,18)):
    rev=f'mac-visual-r{version}'
    path=base/rev
    selected=sha(path/f'Tejas-Mk1-visual-r{version}.blend')
    assert selected==load(path/'study.json')['sha256']==load(path/'reopen.json')['sha256']
    sources[version]=selected
    for kind,pair in tags.items():
        stage=Path('.research')/rev/'shots'/pair[i]
        script=here/(kind+'.py') if kind!='eyes' else here.parents[1]/'r17/review/eyes.py'
        for p in sorted(stage.glob('*.png')):
            if p.stem.startswith('glass') or (staging and not p.with_suffix('.json').exists()):continue
            m=load(p.with_suffix('.json'))
            key=p.stem.rsplit('-',1)[0]
            assert m['source']==selected and m['image']==sha(p)
            assert m['capture']==sha(binpath if key=='panel'else script)
            if key!='panel':assert m['base']==sha(binpath)
            if kind=='sky' and key in ('B','M','R'):key+='full'
            if kind=='eyes' and key in ('aboveL','aboveR'):key='shoulder'+key[-1]
            f=m['frame'];code=f'{key}/{f}'
            stable={k:v for k,v in m.items() if k not in ('source','image')}
            if code in cameras:
                assert cameras[code]==stable,(code,[k for k,v in stable.items() if cameras[code].get(k)!=v])
            cameras[code]=stable
            row=entries.setdefault(code,dict(key=key,frame=f,size=m['size']))
            assert str(version) not in row
            dest=out/f'{version}-{key}-{f}.webp'
            if not dest.exists() or dest.stat().st_mtime<p.stat().st_mtime:
                im=Image.open(p)
                assert im.size==tuple(m['size'])
                im.save(dest,quality=96,method=4)
            filename=str(dest.relative_to(ev));row[str(version)]=filename
            images[filename]=dict(m,output=sha(dest))
            if m.get('offset') is not None:row.update(offset=m['offset'],angles=m['projection'])
            if kind=='eyes':row['eye']=True
            if kind=='register':row['offset2d']=m['anchors']['translation']
            if m.get('photo'):
                ref='../../../References/'+m['photo']
                photo=ev/ref
                digest=sha(photo)
                assert m['photo_digest']==digest
                W,H=Image.open(photo).size
                x,y,w,h=m['crop']
                assert x>=0 and y>=0 and x+w<=W and y+h<=H,(ref,m['crop'],W,H)
                links[ref]=dict(sha256=digest,native=[W,H])
                row.update(ref=ref,crop=m['crop'],native=[W,H])
# Picks in native crop coordinates, taken separately. The absent turn on
# 17 stays unmarked. These points do not fit or transform any photographs.
pins={
 'M/337':(['Bow','Front sill','Aft rim','Rounded turn'],[800,480],
     [[287,136],[381,409],[723,236],[430,176]],
     [[294,142],[373,408],[707,236],None],[[294,142],[373,408],[707,236],[446,175]]),
 'W/73':(['Rim apex','Raised edge','Front sill','Rounded turn'],[1496,1104],
     [[858,99],[1032,183],[1042,969],[368,490]],
     [[900,129],[1035,155],[1033,988],None],[[900,129],[1035,155],[1033,988],[402,443]]),
 'Wflat/73':(['Rim apex','Raised edge','Front sill','Rounded turn'],[1496,1104],
     [[858,99],[1032,183],[1042,969],[368,490]],
     [[935,121],[1034,158],[1034,988],None],[[935,121],[1034,158],[1034,988],[402,487]]),
 'A1/1':(['Centre insert','Right insert','Upper crossbar','Rounded turn'],[680,383],
     [[241,169],[375,231],[281,201],[234,109]],
     [[268,191],[390,254],[265,210],None],[[268,191],[390,254],[265,210],[256,125]])}
for code,(labels,grid,*sets)in pins.items():
    if code in entries:entries[code].update(landmarks=labels,grid=grid,picks=sets)
paired={k:v for k,v in entries.items() if '18'in v and '17'in v}
if not staging:
    assert len(entries)==len(cameras)==len(paired)==44 and len(images)==88
    assert sources[17]==load(ev/'study.json')['direct_parent_sha256']
    assert load(ev/'display-check.json')['source']==sources[18]
    for test in ('canopy','glass'):assert load(ev/(test+'-check.json'))['sha256']==sources[18]
    record=dict(sources=sources,pack=sha(__file__),
        matching='M and R use the long-lens 10 studio projections. B comes from the 12 perspective fit. The local variants shift only the image plane. WAC uses rough rim and surrounding picks. A2 and A3 use earlier camera estimates, with a lower A1 test. Stationary studio horizon, no occupant. All picks approximate.',
        pairs=len(paired),references=links,picks=pins,images=images)
    (ev/'captures.json').write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
(ev/'views.js').write_text('const shots = '+json.dumps(paired,separators=(',',':'))+';\n')
print('Paired',len(paired),'images',len(images),'local sources',len(links))
