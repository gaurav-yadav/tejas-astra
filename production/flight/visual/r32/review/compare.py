"""Package paired 31 and 32 renders in lossless WebP. Keep photographs
local. All marker positions are separate visual picks in the named crops."""
from pathlib import Path
import hashlib,json
from PIL import Image
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(Path(f).read_text())
base=Path('production/evidence')
dest=base/'mac-visual-r32'
out=dest/'views'
out.mkdir(exist_ok=True)
here=Path(__file__).resolve().parent
fits='A1-0001 A2-0001 A3-0001 W-0073 Wflat-0073'.split()
inside='forward-0001 level-eye-0001 glanceUp-0001 panel-0373 leftArch-0001 rightArch-0001 leftArch-0073 rightArch-0073 forward-0073'.split()
travel=[f'hold-{i:04d}'for i in (25,39,49,61,73,109,121,133,145)]
outside='windscreenL-0001 windscreenR-0001 canopyL-0073 canopyR-0073 lipLRake-0073 lipRRake-0073'.split()
stack=fits+inside+travel+outside
poses={};pictures={};renders={};origins={};guides={}
for n in (31,32):
    name=f'mac-visual-r{n}'
    folder=base/name
    study=read(folder/'study.json')
    digest=sha(folder/study['file'])
    assert digest==study['sha256']==read(folder/'reopen.json')['sha256']
    if n==32:assert study['direct_parent_sha256']==origins[31]
    origins[n]=digest
    for k in stack:
        path='fitting' if k in fits else 'arcs'
        f=Path('.research')/name/'shots'/path/(k+'.json')
        d=read(f)
        im=f.with_suffix('.png')
        assert d['lens']==k.rsplit('-',1)[0].replace('Rake','') and d['frame']==int(k[-4:])
        assert d['projection']==('ORTHO' if k in outside or k.startswith('Wflat') else 'PERSP')
        assert d['source']==digest and d['image']==sha(im)
        common=sha(here.parents[2]/'motion/capture.py')
        if k in fits:
            assert d['base']==common and d['capture']==sha(here.parents[1]/'r18/review/oblique.py')
            assert d['size']==[1536,1134 if k.startswith('W') else 864] and d['samples']==7
            assert d['photo_digest']==sha(Path('References')/d['photo'])
        else:
            assert d['capture']==common and d['lenses']==sha(here/'angles.py')
            assert d['views']==sha(here.parents[2]/'cockpit/views.py')
            assert d['size']==[1216,684] and d['samples']==6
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
def guide(k,crop,pins,zone,marks,names):
    photo(k,poses[k]['photo'],crop,pins,marks,zone,names)
arc=['dark row on the high shoulder','centre insert','right insert','top of HUD frame']
guide('A2-0001',[570,321,672,504],[[237,138],[199,196],[494,371],[277,253]],
      [462,280,560,420],[[222,123],[162,164],[403,292],[214,202]],arc)
guide('A1-0001',[570,321,660,495],[[228,111],[177,164],[424,319],[202,221]],
      [462,280,560,420],[[206,106],[147,148],[392,280],[170,192]],arc)
guide('A3-0001',[570,321,660,495],[[208,172],[218,239],[507,385],[247,306]],
      [462,280,560,420],[[196,129],[176,175],[403,276],[225,205]],arc)
guide('W-0073',[260,0,1232,1100],[[270,468],[393,207],[829,766],[696,238]],
      [260,0,1232,1100],[[297,492],[441,251],[829,767],[668,211]],
      ['raised outer strip','dark liner','fixed windscreen flange','exposed end region'])
guide('Wflat-0073',[400,10,720,540],[[132,394],[312,178],[562,259]],
      [400,10,720,540],[[179,394],[335,241],[538,241]],
      ['fine points on the edge','liner','gap and end hardware · simplified in the model'])
assert len(pictures)==len(set(stack))==29 and len(renders)==58
(dest/'views.js').write_text('const pictures='+json.dumps(pictures,indent=1)+';\n')
(dest/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,guides=guides,
    pack=sha(__file__),view_record=sha(dest/'views.js'),comparisons=len(pictures),unique_pairs=len(poses),
    limit='Five marked pairs and four sources. WAC has two estimates of the projection. The three LIMA frames share one video and may differ from the service fit.'),indent=1)+'\n')
print('Paired 32',len(pictures),len(renders))
