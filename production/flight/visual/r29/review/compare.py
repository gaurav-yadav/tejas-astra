"""Package paired 28 and 29 renders in lossless WebP. Keep photographs
local. All marker positions are separate visual picks in the named crops."""
from pathlib import Path
import hashlib,json
from PIL import Image
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(Path(f).read_text())
base=Path('production/evidence')
dest=base/'mac-visual-r29'
out=dest/'views'
out.mkdir(exist_ok=True)
here=Path(__file__).resolve().parent
known=here.parents[1]/'r26/review/see.py'
stack='rim context turn sun shade inboard outboard forward panel left right openEye upper A2 A3 front'.split()
poses={};pictures={};renders={};origins={};guides={}
for n in (28,29):
    name=f'mac-visual-r{n}'
    folder=base/name
    study=read(folder/'study.json')
    digest=sha(folder/study['file'])
    assert digest==study['sha256']==read(folder/'reopen.json')['sha256']
    if n==29:assert study['direct_parent_sha256']==origins[28]
    origins[n]=digest
    for k in stack:
        f,=list((Path('.research')/name/'shots/returns').glob(k+'-*.json'))
        d=read(f)
        im=f.with_suffix('.png')
        assert d['projection']=='PERSP' and d['lens']==k
        assert d['source']==digest and d['image']==sha(im)
        assert d['capture']==sha(here/'angle.py') and d['shared']==sha(known)
        assert d['base']==sha(here.parents[2]/'motion/capture.py')
        assert d['eyes']==sha(here.parents[2]/'cockpit/views.py')
        assert d['size'][0]==1088 and d['samples']==6
        if 'photo'in d:
            assert d['previous']==sha(base/'mac-visual-r21/captures.json')
            assert d['photo_digest']==sha(Path('References')/d['photo'])
        match={a:b for a,b in d.items()if a not in ('image','source')}
        assert match==poses.setdefault(k,match)
        target=out/f'{n}-{k}.webp'
        with Image.open(im) as pic:
            assert list(pic.size)==d['size'] and pic.mode=='RGB'
            if not target.exists():pic.save(target,method=4,lossless=True)
            with Image.open(target)as disk:assert disk.convert('RGB').tobytes()==pic.tobytes()
        key='views/'+target.name
        pictures.setdefault(k,dict(frame=d['frame'],size=d['size']))[str(n)]=key
        renders[key]=dict(source=digest,render=d['image'],sha256=sha(target))
def photo(k,file,crop,pins,marks,zone,names):
    src=Path('References/Cockpit-19')/file
    d=pictures[k]
    with Image.open(src)as pic:native=list(pic.size)
    for bounds,box,points in ((native,crop,pins),(d['size'],zone,marks)):
        x,y,w,h=box
        assert 0<=x<x+w<=bounds[0] and 0<=y<y+h<=bounds[1]
        assert all(0<=a<w and 0<=b<h for a,b in points)
        assert len(points)==len(names)
    assert crop[2]*zone[3]==crop[3]*zone[2]
    guides[k]=dict(photo=str(src),sha256=sha(src),reference=pins,crop=crop,zone=zone,location=marks,names=names)
    d.update(ref='../../../'+str(src),native=native,reference=pins,crop=crop,location=marks,zone=zone,names=names)
for k in ('photo','show'):pictures[k]=dict(pictures['rim'])
for k,file,crop,pins in [
    ('rim','Frontlines-03m26s.png',[300,230,288,162],[[48,110],[79,70],[158,80],[231,90]]),
    ('photo','DDR-2019-cockpit.jpg',[101,238,256,144],[[59,123],[73,77],[139,85],[199,120]]),
    ('show','HAL-2019-00m15s.jpg',[645,248,224,126],[[56,85],[70,52],[115,66],[165,78]])]:
    photo(k,file,crop,pins,[[198,400],[246,236],[557,237],[880,385]],[0,0,1088,612],
          ['low ring area','upper square area','small left display','inboard accent area'])
photo('front','Frontlines-03m26s.png',[192,134,640,360],[[156,206],[268,176],[339,186],[271,243]],
      [[164,202],[230,167],[294,185],[232,221]],[178,32,544,306],
      ['low ring area','small left display','inboard accent area','lower key row'])
assert len(pictures)==18 and len(renders)==32
(dest/'views.js').write_text('const pictures='+json.dumps(pictures,indent=1)+';\n')
(dest/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,guides=guides,
    pack=sha(__file__),view_record=sha(dest/'views.js'),comparisons=len(pictures),unique_pairs=len(poses),
    limit='Rim, DDR and HAL share the same rendered crop. Front is the earlier 21 perspective fit. A2 and A3 use earlier views for cockpit context only. The helmet obscures the left detail. Markers indicate regions in both versions even when a feature is absent.'),indent=1)+'\n')
print('Paired 29',len(pictures),len(renders))
