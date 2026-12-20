"""Package the two saved cockpit copies, with local-only frame crops
and three optional finish trials. No photographic image is written.
"""
from pathlib import Path
import hashlib,json,sys
from PIL import Image
here=Path(__file__).resolve().parent
base=Path('production/evidence')
ev=base/'mac-visual-r42'
views=ev/'views'
views.mkdir(exist_ok=True)
work=Path('.research/mac-visual-r42')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
registry=here.parents[1]/'r34/review/register.py'
pairs='frontBridge limaBridge returnFace returnLow returnFaceDim portInsideSun starInsideSun panel panelDim left right start low retract landing open forward'.split()
options='returnFace frontBridge limaBridge returnLow'.split()
sets={}
shots={}
frames={}
sources={}
def inspect(n,path):
    st=read(path/'study.json')
    assert st['sha256']==sha(path/st['file'])
    if type(n)==int:assert read(path/'reopen.json')['sha256']==st['sha256']
    if n!=41:assert st['direct_parent_sha256']==sources[41]['sha256']
    sources[n]=dict(sha256=st['sha256'],parent=st['direct_parent_sha256'],scripts=st['scripts'])
def emit(key,n,trial):
    folder=work/'shots'/('fit42-'+n)if trial else Path(f'.research/mac-visual-r{n}/shots/fit42')
    path,=folder.glob(key+'-*.json')
    p=path.with_suffix('.png')
    d=read(path)
    assert sha(p)==d['image'] and d['source']==sources[n]['sha256']
    assert d['calibration']==sha(registry)and d['capture']==sha(here/'see.py')
    assert d['base']==sha(here.parents[2]/'motion/capture.py')
    assert d['eyes']==sha(here.parents[2]/'cockpit/views.py')
    assert d['frame']=={'frontBridge':1,'limaBridge':1,'start':1,'retract':289,'landing':601,'open':73}.get(key,373)
    assert d['samples']==(4 if trial else 6 if key in pairs[:7]else 7)
    field=('study-'if trial else '')+key
    record={k:v for k,v in d.items()if k not in ('image','source')}
    assert frames.setdefault(field,record)==record,(field,n)
    target=views/f'{n}-{key}.webp'
    with Image.open(p)as im:
        assert im.mode=='RGB' and list(im.size)==d['size']
        if not target.exists():im.save(target,lossless=True,method=2)
        with Image.open(target)as cp:assert cp.convert('RGB').tobytes()==im.tobytes()
    name='views/'+target.name
    shots[name]=dict(source=d['source'],render=d['image'],sha256=sha(target))
    row=sets.setdefault(field,dict(frame=d['frame'],size=d['size']))
    row[n]=name
    if 'photo'in d:
        assert d['photo_digest']==sha(Path(d['photo']))
        row['local']=dict(path='../../../'+d['photo'],digest=d['photo_digest'],crop=d['crop'],
            size=d['fit']['original_frame'],label=('Frontlines · 03:28.6'if key=='frontBridge'else 'LIMA · 03:18'))
for n in [41,42]:inspect(n,base/f'mac-visual-r{n}')
for n in 'abc':inspect(n,work/'work'/n)
assert sources['c']==sources[42]
for k in options:
    for n in 'abc':emit(k,n,True)
if 'options'in sys.argv:sys.exit(0)
for k in pairs:
    for n in [41,42]:emit(k,n,False)
assert len(shots)==46 and len(sets)==21
for k in options:
    older=frames['study-'+k]
    for prop in ('frame','lens_mm','projection','shift','transform','light'):
        assert older[prop]==frames[k][prop]
(ev/'views.js').write_text('const views='+json.dumps({k:sets[k]for k in pairs},indent=1)+';\n')
(ev/'options.js').write_text('const choices='+json.dumps({k:sets['study-'+k]for k in options},indent=1)+';\n')
(ev/'captures.json').write_text(json.dumps(dict(packer=sha(Path(__file__)),sources=sources,
    images=shots,records=frames,notes='41 and 42 are the selected, reopened pair. All three alternatives start at 41. Trial c and 42 have the same binary. Pixel dimensions and samples differ for auditions. Photographs are external local files.'),indent=1)+'\n')
print('Verified',len(shots),'renders')
