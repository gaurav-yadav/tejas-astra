"""Pair the original renders of identical cameras in 18 and 19. Keep
photographs at their original locations on the source machine. --preview
makes an interim index of completed pairs while the shots are rendering.
"""
from pathlib import Path
import hashlib,json,sys
from PIL import Image
ev=Path('production/evidence/mac-visual-r19')
out=ev/'views';out.mkdir(exist_ok=True)
here=Path(__file__).resolve().parent
v18=here.parents[1]/'r18/review'
fixed=here.parents[1]/'r17/review/eyes.py'
base=Path('production/flight/motion/capture.py')
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
staging='--preview'in sys.argv
parent=ev.parent/'mac-visual-r18'
oldviews=json.loads((parent/'views.js').read_text().partition('=')[2].split(';\n')[0])
sources={};images={};cameras={};items={};refs={}
jobs=[
 ('optics','opticsa',here/'optic.py',None),
 ('insidec','inside',fixed,['forward','forwardLow','bow','bowLow','level','up','crosswind']),
 ('posesc','installed',v18/'oblique.py',None),
 ('bright','bright',here/'light.py',None),
 ('fitc','registered',v18/'register.py',None),
 ('opticouter','outer',v18/'sky.py',['highL','highR','sideL','sideR','over','front','back'])]
for index,version in enumerate((18,19)):
    tag=f'mac-visual-r{version}'
    folder=ev.parent/tag
    head=sha(folder/f'Tejas-Mk1-visual-r{version}.blend')
    assert head==load(folder/'study.json')['sha256']==load(folder/'reopen.json')['sha256']
    sources[version]=head
    for left,right,script,filterkeys in jobs:
        stage=Path('.research')/tag/'shots'/[left,right][index]
        for src in sorted(stage.glob('*.png')):
            key=src.stem.rsplit('-',1)[0]
            if key.startswith('glass') or (filterkeys and key not in filterkeys):continue
            if staging and not src.with_suffix('.json').exists():continue
            m=load(src.with_suffix('.json'))
            if key=='up'and m['frame']!=373:continue
            assert m['source']==head and m['image']==sha(src)
            assert m['capture']==sha(base if key=='panel'else script),(key,script)
            if key!='panel':assert m['base']==sha(base)
            if left=='bright':key+='Day'
            f=m['frame']
            code=f'{key}/{f}'
            signature={k:v for k,v in m.items() if k not in ('source','image')}
            if code in cameras:
                assert cameras[code]==signature,(code,[k for k,v in signature.items()if cameras[code].get(k)!=v])
            cameras[code]=signature
            row=items.setdefault(code,dict(key=key,frame=f,size=m['size']))
            assert str(version) not in row
            dest=out/f'{version}-{key}-{f}.webp'
            if not dest.is_file() or dest.stat().st_mtime<src.stat().st_mtime:
                im=Image.open(src)
                assert im.size==tuple(m['size'])
                im.save(dest,quality=96,method=4)
            file=str(dest.relative_to(ev))
            row[str(version)]=file
            images[file]=dict(m,output=sha(dest))
            if m.get('offset')is not None:row.update(offset=m['offset'],angles=m['projection'])
            if m.get('photo'):
                ref='../../../References/'+m['photo']
                photo=ev/ref
                assert sha(photo)==m['photo_digest']
                W,H=Image.open(photo).size
                x,y,w,h=m['crop']
                assert x>=0 and y>=0 and x+w<=W and y+h<=H
                row.update(ref=ref,native=[W,H],crop=m['crop'])
                refs[ref]=dict(sha256=m['photo_digest'],native=[W,H])
                if m.get('sky_scale'):row['backdrop']=m['sky_scale']
                if m.get('anchors'):row['offset2d']=m['anchors']['translation']
# Source landmarks picked on 632 px wide display versions of the complete
# LIMA frames. Stable geometry between the two renders. The measured
# projections describe the screen, not an asserted physical installation.
labels=['Upper centre insert','Upper right corner','Hood shoulder','Right insert']
landmarks={
 'A2':([[249,170],[277,193],[303,256],[359,243]],[[252,184],[286,200],[309,258],[354,241]]),
 'A3':([[249,184],[285,205],[314,265],[366,250]],[[264,187],[296,198],[318,249],[361,236]])}
for full,row in items.items():
    k=row['key'].removesuffix('Day')
    if k in landmarks:
        photo,model=landmarks[k]
        row.update(landmarks=labels,grid=[632,355.5],picks=[photo,model,model])
    elif k in ('M','W','Wflat','A1'):
        ref=oldviews[f'{k}/{row["frame"]}']
        picks=ref['picks']
        row.update(landmarks=ref['landmarks'],grid=ref['grid'],picks=[picks[0],picks[2],picks[2]])
    if k in ('A1','A2','A3'):
        # Normalized rectangle shared by the photo and each model image.
        row['detail']=[152,109 if k!='A1'else 74,274,212,632,355.5]
paired={k:v for k,v in items.items() if '18'in v and '19'in v}
if not staging:
    assert len(items)==len(paired)==48 and len(images)==96,(len(items),len(paired),len(images))
    assert sources[18]==load(ev/'study.json')['direct_parent_sha256']
    assert load(ev/'display-check.json')['source']==sources[19]
    for t in ('optic','glass','canopy'):assert load(ev/(t+'-check.json'))['sha256']==sources[19]
    record=dict(sources=sources,pack=sha(__file__),baseline_guide=sha(parent/'views.js'),
        limits='All LIMA camera hypotheses precede 19. Bright views use the same offsets and a stronger synthetic sky and ground. Exposure, activity, head movement, projected locations, photo optics and exact finish remain approximate. WAC has two camera models. M, R, B retain the translated 18 crop windows.',
        pairs=len(paired),references=refs,landmark_sets={k:{i:v[i] for i in ('grid','landmarks','picks')} for k,v in paired.items() if 'picks'in v},images=images)
    (ev/'captures.json').write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
(ev/'views.js').write_text('const shots = '+json.dumps(paired,separators=(',',':'))+';\n')
print('Paired',len(paired),len(images),'photos',len(refs))
