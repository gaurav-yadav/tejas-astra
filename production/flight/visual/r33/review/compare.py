"""Package paired 32 and 33 renders in lossless WebP. Keep photographs
local. All marker positions are separate visual picks in the named crops."""
from pathlib import Path
import hashlib,json
from PIL import Image
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(Path(f).read_text())
base=Path('production/evidence')
dest=base/'mac-visual-r33'
out=dest/'views'
out.mkdir(exist_ok=True)
here=Path(__file__).resolve().parent
fits='W-0073 Wflat-0073'.split()
side='A-0073 B-0073 guide17-0073 C-0073 bengaluru-0073'.split()
closed='M-0337 R-0001 L-0001'.split()
travel=[f'port-{f:04d}'for f in (1,39,49,61,73,121,145)]
inside='close-0001 lift-0049 lift-0073 across-0073 hinge-0001'.split()
outside='profile-0073 edge-0073 back-0073 seam-0001 seamRake-0001 seam-0033 seam-0139 seamR-0001 edgeRake-0073 leftWide-0073 rightWide-0073'.split()
stack=fits+side+closed+travel+inside+outside+['low-0073','below-0073']
poses={};pictures={};renders={};origins={};guides={}
for n in (32,33):
    name=f'mac-visual-r{n}'
    folder=base/name
    study=read(folder/'study.json')
    digest=sha(folder/study['file'])
    assert digest==study['sha256']==read(folder/'reopen.json')['sha256']
    if n==33:assert study['direct_parent_sha256']==origins[32]
    origins[n]=digest
    for k in stack:
        path='fitting' if k in fits else 'portfit' if k in side else 'closedlip' if k in closed else 'return'
        f=Path('.research')/name/'shots'/path/(k+'.json')
        d=read(f)
        im=f.with_suffix('.png')
        assert d.get('lens',d.get('view'))==k.rsplit('-',1)[0].replace('Rake','') and d['frame']==int(k[-4:])
        assert d['source']==digest and d['image']==sha(im)
        common=sha(here.parents[2]/'motion/capture.py')
        assert d['samples']==(7 if k in fits else 6)
        if k in side:
            assert d['size'][0]==1440 and d['scripts']['capture.py']==common
            for script in ['match.py','photos.py']:
                assert d['scripts'][script]==sha(here.parents[1]/'r12/review'/script)
            assert 'camera' in d and d['kind'] in ('inherited perspective','long lens estimate')
        elif k in fits+closed:
            assert d['base']==common and d['capture']==sha(here.parents[1]/'r18/review'/('oblique.py' if k in fits else 'sky.py'))
            assert d['size'][0]==(1536 if k in fits else 1120)
            assert d['photo_digest']==sha(Path('References')/d['photo'])
        else:
            assert d['capture']==common and d['port_script']==sha(here/'port.py')
            assert d['view_script']==sha(here.parents[2]/'cockpit/views.py')
            assert d['projection']==('ORTHO' if k in outside else 'PERSP')
            assert d['size'][0]==1280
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
guide('W-0073',[410,18,720,360],[[428,162],[330,249],[552,275]],
      [411,32,720,360],[[455,166],[371,232],[481,274]],
      ['wedge of light','rail below the glass','small hanging loop'])
guide('Wflat-0073',[410,18,720,360],[[428,162],[330,249],[552,275]],
      [411,32,720,360],[[454,144],[365,230],[497,269]],
      ['daylight in the photo','rail below the glass','loop area'])
corners=['taper into the bow','loop below the first pair','next pair of fittings']
photo('A-0073','Motion-19/LA5014_340.00.png',[240,36,560,280],[[128,113],[184,149],[344,109]],
      [[153,115],[231,172],[403,139]],[226,34,816,408],corners)
photo('B-0073','Motion-19/LA5015_096.40.png',[313,40,704,352],[[165,149],[241,185],[431,153]],
      [[181,99],[268,155],[477,128]],[300,45,800,400],corners)
photo('guide17-0073','IAF_2024_LA5022_open.jpg',[572,204,184,138],[[76,64],[98,62],[120,65]],
      [[203,215],[297,165],[326,207]],[335,125,480,360],
      ['arc','sliver of sky','lower projection'])
guide('M-0337',[1220,1052,560,420],[[214,333],[352,315],[478,232]],
      [175,120,720,540],[[124,442],[313,418],[538,349]],
      ['front corner','lower line','aft rim'])
guide('L-0001',[285,235,210,105],[[85,84],[126,82],[175,59]],
      [120,250,768,384],[[162,344],[315,348],[503,271]],
      ['foot of the bow','sill','rear edge'])
guide('R-0001',[2415,1532,672,336],[[428,259],[302,244],[123,166]],
      [195,130,900,450],[[658,401],[410,393],[219,306]],
      ['fixed windscreen','hinge side','aft rim'])
assert len(pictures)==len(set(stack))==35 and len(renders)==70
(dest/'views.js').write_text('const pictures='+json.dumps(pictures,indent=1)+';\n')
(dest/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,guides=guides,
    pack=sha(__file__),view_record=sha(dest/'views.js'),comparisons=len(pictures),unique_pairs=len(poses),
    limit='Eight marked fits from seven photos. A uses a slightly earlier point of the same shot as the inherited long lens estimate. WAC has two fits. Lower oblique views show camera sensitivity only.'),indent=1)+'\n')
print('Paired 33',len(pictures),len(renders))
