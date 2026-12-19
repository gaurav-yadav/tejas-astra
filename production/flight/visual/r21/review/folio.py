"""Deliver the matched cockpit comparisons. Keep source images at their
original locations. The crops and camera hypotheses are for visual review.
Run with project Python after recording the r20 and r21 takes.
"""
from pathlib import Path
import hashlib,json,sys
from PIL import Image
ev=Path('production/evidence/mac-visual-r21')
out=ev/'views';out.mkdir(exist_ok=True)
here=Path(__file__).resolve().parent
fixed=here.parents[1]/'r17/review/eyes.py'
oblique=here.parents[1]/'r18/review/oblique.py'
base=Path('production/flight/motion/capture.py')
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
staging='--preview'in sys.argv
sources={};images={};cameras={};items={};refs={}
# Local photo and render picks from the two same-scale LIMA crops. The
# camera itself comes from the earlier (pre-finish) r04 inspection.
picks=dict(A2=([(89,35),(174,274),(249,213),(427,218)],[(73,51),(126,212),(157,181),(269,183)]),
           A3=([(113,74),(207,307),(283,242),(462,237)],[(106,43),(159,185),(182,151),(285,153)]))
for n in [20,21]:
    tag=f'mac-visual-r{n}'
    folder=ev.parent/tag
    source=sha(folder/f'Tejas-Mk1-visual-r{n}.blend')
    assert source==load(folder/'study.json')['sha256']==load(folder/'reopen.json')['sha256']
    sources[n]=source
    for job,script in [('face',fixed),('glare',here/'card.py'),('lowmount',here/'close.py'),('lima',oblique)]:
        shots=Path('.research')/tag/'shots'/(job+str(n))
        for path in sorted(shots.glob('*.json')):
            name=path.stem.rsplit('-',1)[0]
            if name in ('wheel','glassL'):continue
            pic=path.with_suffix('.png')
            m=load(path)
            assert m['source']==source and m['image']==sha(pic)
            if job=='face' and name=='panel' and m['frame']==373:assert m['capture']==sha(base)
            else:assert m['capture']==sha(script) and m['base']==sha(base)
            code=f"{name}/{m['frame']}"
            fields={k:v for k,v in m.items()if k not in ('source','image')}
            assert cameras.setdefault(code,fields)==fields,code
            row=items.setdefault(code,dict(key=name,frame=m['frame'],size=m['size']))
            assert str(n)not in row
            dest=out/f'{n}-{path.stem}.webp'
            if not dest.is_file()or dest.stat().st_mtime<pic.stat().st_mtime:
                im=Image.open(pic);assert im.size==tuple(m['size'])
                im.save(dest,quality=97,method=4)
            file=str(dest.relative_to(ev))
            row[str(n)]=file
            images[file]=dict(m,output=sha(dest))
            if 'target'in m:row.update(target=m['target'],power=m['power'])
            if 'offset'in m:row.update(offset=m['offset'],angles=m['projection'])
            if m.get('photo'):
                ref='../../../References/'+m['photo']
                photo=ev/ref
                assert sha(photo)==m['photo_digest']
                W,H=Image.open(photo).size
                x,y,w,h=m['crop']
                assert x>=0 and y>=0 and x+w<=W and y+h<=H
                row.update(ref=ref,native=[W,H],crop=m['crop'])
                refs[ref]=dict(sha256=m['photo_digest'],native=[W,H])
                if name=='front':
                    assert m['fit']==sha(here/'fitpanel.py')
                    i=[0,6,8,9,10,13];a=m['method']
                    row.update(marks=[a['keys'][k]for k in i],distance=[a['distance'][k]for k in i],
                        photo=[a['photo'][k]for k in i],model=[a['model'][k]for k in i],grid=[1280,540])
                else:
                    a,b=picks[name]
                    row.update(marks=['Brow step','Keypad foot','Right screen corner','Upper side window'],
                        photo=[[x+640,y+714]for x,y in a],model=[[(x+404)*1920/1216,(y+452)*1920/1216]for x,y in b],grid=[1920,1080])
paired={k:v for k,v in items.items()if '20'in v and '21'in v}
print('Matched',len(paired),'Images',len(images),'Local references',len(refs))
if not staging:
    assert len(items)==len(paired)==33 and len(images)==66 and len(refs)==3
    assert sources[20]==load(ev/'study.json')['direct_parent_sha256']
    assert load(ev/'display-check.json')['source']==sources[21]
    record=dict(sources=sources,pack=sha(__file__),pairs=len(paired),references=refs,images=images,
       limits='LIMA uses r04 cameras. The Frontlines crop uses rough pinhole registration on eight face corners. The photo and both models have separate coordinates. No exact camera, glare level or hardware identification is implied.')
    (ev/'captures.json').write_text(json.dumps(record,indent=1)+'\n')
(ev/'views.js').write_text('const pairs='+json.dumps(paired,ensure_ascii=False,indent=1)+';\n')
