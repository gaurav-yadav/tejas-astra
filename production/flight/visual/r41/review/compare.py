"""Saved pairs for the small 41 repair. Use the actual full close views
for the default comparison. Photographs are read locally on demand.
"""
from pathlib import Path
from PIL import Image
import hashlib,json
here=Path(__file__).resolve().parent
photo=Path('References')
ev=Path('production/evidence')
dest=ev/'mac-visual-r41'
out=dest/'views'
out.mkdir(exist_ok=True)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_text())
fits=ev/'mac-visual-r39/poses.json'
refs=read(fits)['views']
trace=json.loads((dest/'trace.js').read_text().split('=',1)[1].strip()[:-1])
assert trace['before']==40 and trace['after']==41
pages={}
cameras={}
hashes={}
origins={}
for n in (40,41):
    study=ev/f'mac-visual-r{n}'
    info=read(study/'study.json')
    source=sha(study/info['file'])
    assert source==info['sha256']==read(study/'reopen.json')['sha256']
    origins[n]=source
    if n==41:
        assert info['direct_parent_sha256']==origins[40]
        assert read(study/'root-check.json')['source']==source
    base=Path('.research')/study.name/'shots'
    exact=trace['versions'][str(n)]
    assert exact['hash']==source
    for light in ('low','high'):
        for side in 'RL':
            name=side+light
            item=pages.setdefault(name,dict(size=[640,480],frame=1))
            record=exact['sides'][side]['images'][light]
            item[n]=record['path']
            assert sha(dest/item[n])==record['sha']
            hashes[item[n]]=dict(sha256=record['sha'],source=source,render=record['image'])
    for key in 'lowerR lowerL acrossR acrossL crossR crossL both meena v06 aw04'.split():
        fit=key in refs
        folder='root'if fit else 'shoulder'
        name=key+'-detail'if fit else key
        meta,=(base/folder).glob(name+'-*.json')
        d=read(meta)
        im=meta.with_suffix('.png')
        assert d['source']==source and d['image']==sha(im)
        assert d['setup']==sha(here.parents[2]/'motion/capture.py')
        assert d['samples']==8
        p=pages.setdefault(key,dict(size=d['size'],frame=d['frame']))
        if fit:
            ref=refs[key]
            assert ref['local']==d['span'] and d['poses']==sha(fits)
            assert d['mode']=='weighted' and d['projection']=='PERSP'
            assert d['script']==sha(here.parents[1]/'r39/review/shoot.py')
            assert d['frame']==ref['frame'] and d['tanks']==ref['tanks']
            assert sha(photo/ref['photo'])==ref['photo_sha256']
            p['local']=dict(path='../../../References/'+ref['photo'],crop=d['span'],size=ref['size'],digest=ref['photo_sha256'])
        else:
            assert d['projection']=='ORTHO'and d['lens']==key
            assert d['script']==sha(here/'plates.py')
        geometry={k:v for k,v in d.items()if k not in ('source','image')}
        assert geometry==cameras.setdefault(key,geometry)
        target=out/f'{n}-{key}.webp'
        with Image.open(im)as pic:
            assert pic.mode=='RGB' and list(pic.size)==p['size']
            if not target.exists():pic.save(target,method=5,lossless=True)
            with Image.open(target)as copy:assert pic.tobytes()==copy.convert('RGB').tobytes()
        file='views/'+target.name
        p[n]=file
        hashes[file]=dict(sha256=sha(target),source=source,render=d['image'])
assert len(pages)==14 and len(hashes)==28
data=dict(art=pages,poses=cameras,sources=origins,images=hashes,
          trace=sha(dest/'trace.js'),pair_script=sha(Path(__file__)))
(dest/'views.js').write_text('const views='+json.dumps(pages,indent=1)+';\n')
(dest/'captures.json').write_text(json.dumps(data,indent=1)+'\n')
print('Verified',len(hashes),'lossless views')
