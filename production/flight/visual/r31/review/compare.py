"""Package paired 30 and 31 renders in lossless WebP. Keep photographs
local. All marker positions are separate visual picks in the named crops."""
from pathlib import Path
import hashlib,json
from PIL import Image
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(Path(f).read_text())
base=Path('production/evidence')
dest=base/'mac-visual-r31'
out=dest/'views'
out.mkdir(exist_ok=True)
here=Path(__file__).resolve().parent
known=here.parents[1]/'r26/review/see.py'
cheeks='cheekL cheekR windowL windowR sideL sideR rakeL rakeR rearEyeL rearEyeR'.split()
fabric='down openLeft over buckle seatpan pad glance openRight seatSun bankL bankR shadeSeat'.split()
stack=cheeks+fabric
poses={};pictures={};renders={};origins={};guides={}
for n in (30,31):
    name=f'mac-visual-r{n}'
    folder=base/name
    study=read(folder/'study.json')
    digest=sha(folder/study['file'])
    assert digest==study['sha256']==read(folder/'reopen.json')['sha256']
    if n==31:assert study['direct_parent_sha256']==origins[30]
    origins[n]=digest
    for k in stack:
        path='cheeks' if k in cheeks else 'weave'
        f,=list((Path('.research')/name/'shots'/path).glob(k+'-*.json'))
        d=read(f)
        im=f.with_suffix('.png')
        assert d['projection']=='PERSP' and d['lens']==k
        assert d['source']==digest and d['image']==sha(im)
        assert d['lighting']==sha(known)
        assert d['base']==sha(here.parents[2]/'motion/capture.py')
        if k in cheeks:
            assert d['capture']==sha(here/'cheek.py') and d['parent_script']==sha(here/'look.py')
            assert d['size']==[960,540] and d['samples']==5
        else:
            assert d['capture']==sha(here/'look.py')
            assert d['size']==[1088,612] and d['samples']==6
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
    src=Path('References')/file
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
photo('cheekL','Motion-19/LA5014_343.40.png',[646,284,192,144],
      [[68,74],[77,90],[93,55]],[[198,155],[288,206],[373,98]],[220,64,480,360],
      ['small inset','red panel and diagonal band','rear support'])
photo('sideL','Motion-19/LA5014_340.00.png',[583,259,288,216],
      [[85,53],[130,98],[235,62]],[[176,232],[428,240],[680,359]],[120,0,720,540],
      ['cushion edge','near marking','pale rear housing'])
photo('cheekR','Cockpit-19/IAF-00m32s8.jpg',[539,448,396,297],
      [[212,222],[259,132]],[[191,203],[280,156]],[260,64,480,360],
      ['striped region','pale rectangular inset'])
photo('down','Cockpit-19/DDR-2019-cockpit.jpg',[99,780,600,450],
      [[431,344],[152,167],[295,106]],[[360,328],[244,265],[396,108]],[144,4,800,600],
      ['cloth field','left webbing area','front centre · loop absent in both models'])
assert len(pictures)==22 and len(renders)==44
(dest/'views.js').write_text('const pictures='+json.dumps(pictures,indent=1)+';\n')
(dest/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,guides=guides,
    pack=sha(__file__),view_record=sha(dest/'views.js'),comparisons=len(pictures),unique_pairs=len(poses),
    limit='Four local photo crops. Registration is by visible region only. The projection, straps and occlusion differ. Markers name an area even when the feature is missing or obscured.'),indent=1)+'\n')
print('Paired 31',len(pictures),len(renders))
