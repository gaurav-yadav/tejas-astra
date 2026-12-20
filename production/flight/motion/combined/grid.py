"""Package direct captures of the combined-pose study.
The proof grid only re-encodes the selected study renders.
"""
from pathlib import Path
import hashlib,json,sys
from PIL import Image
here=Path(__file__).resolve().parent
ev=Path('production/evidence/mac-combined-21')
prev=ev.with_name('mac-visual-r21')
shots=Path('.research/mac-visual-r21/shots/stress')
dest=ev/'poses'
dest.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
source=sha(prev/'Tejas-Mk1-visual-r21.blend')
check=read(ev/'mixed-check.json')
assert source==check['source']==read(prev/'study.json')['sha256']==read(prev/'reopen.json')['sha256']
assert sha(here/'cases.py')==check['poses'] and sha(here/'crosscheck.py')==check['script']
for how in ('clean','pair'):
    d=read(ev/f'scrub-{how}.json')
    assert d['sha256']==source and sha(here/'scrub.py')==d['script']
    assert not d['reverse_mismatches']and d['frames']==d['reverse_frames']==673
images={};rows={};cameras={}
for file in sorted(shots.glob('*.json')):
    m=read(file)
    if m['lens']=='wheel':continue
    name=m['case']
    mode='Mix'if m['mixed']else 'Saved'
    label=mode+('Pair'if m['tanks']else '')
    orig=file.with_suffix('.png')
    assert sha(orig)==m['image'] and source==m['source']
    assert m['poses']==check['poses']and m['wrapper']==sha(here/'mix.py')
    assert m['capture']==sha(here.parent/'capture.py')
    assert m['base']==sha(here.parents[1]/'visual/r14/review/track.py')
    assert m['checked_angles']==check['samples'][name+mode]['angles']
    assert m['frame']==check['samples'][name+mode]['base']
    signature={k:m[k]for k in ('frame','transform','world_camera','projection','size','samples','floor','light','span')}
    assert cameras.setdefault(name,signature)==signature
    target=dest/(name+label+'.webp')
    if not target.exists() or target.stat().st_mtime<orig.stat().st_mtime:
        with Image.open(orig)as im:
            assert im.size==(1184,666)
            im.save(target,quality=96,method=5)
    row=rows.setdefault(name,dict(frame=m['frame'],views={}))
    if m['mixed']:row['sources']=m['source_frames']
    assert label not in row['views']
    row['views'][label]=str(target.relative_to(ev))
    images[target.name]=dict(m,webp=sha(target))
finished={k:v for k,v in rows.items()if len(v['views'])==4}
print(len(finished),'groups',len(images),'states')
if '--preview'not in sys.argv:
    assert len(images)==52 and len(finished)==len(rows)==13
    record=dict(source=source,converter=sha(__file__),cameras=len(rows),captures=images)
    (ev/'pose-records.json').write_text(json.dumps(record,indent=1)+'\n')
(ev/'poses.js').write_text('const variants='+json.dumps(finished,indent=1)+';\n')
