"""Build the vacant-seat review from matched before and after renders.
The single uncalibrated photograph is read only in the local browser.
The two sets of markers in its crops are visual estimates.
"""
from pathlib import Path
import hashlib,json
from PIL import Image
here=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(Path(f).read_text())
base=Path('production/evidence')
dest=base/'mac-visual-r36'
out=dest/'views'
out.mkdir(exist_ok=True)
detail='vacant loop loopSun loopDim fromLeft fromRight gap gapR hand'.split()
whole='down glance shadeSeat openLeft openRight over seatpan seatSun bankL bankR'.split()
poses={};pictures={};renders={};origins={};guides={}
look=here.parents[1]/'r31/review/look.py'
for n in (35,36):
    name=f'mac-visual-r{n}'
    folder=base/name
    study=read(folder/'study.json')
    digest=sha(folder/study['file'])
    assert digest==study['sha256']==read(folder/'reopen.json')['sha256']
    if n==36:assert study['direct_parent_sha256']==origins[35]
    origins[n]=digest
    for k in detail+whole:
        tag='detail'if k in detail else 'chair'
        f,=list((Path('.research')/name/'shots'/tag).glob(k+'-*.json'))
        d=read(f)
        im=f.with_suffix('.png')
        assert d['projection']=='PERSP' and d['lens']==k and d['source']==digest and d['image']==sha(im)
        assert d['base']==sha(here.parents[2]/'motion/capture.py')
        assert d['lighting']==sha(here.parents[1]/'r26/review/see.py')
        if k in detail:
            assert d['capture']==sha(here/'seat.py') and d['parent_script']==sha(look)
        else:
            assert d['capture']==sha(look)
        assert d['size']==[1152,648] and d['samples']==(8 if k in detail else 7)
        match={a:b for a,b in d.items()if a not in ('image','source')}
        assert match==poses.setdefault(k,match)
        target=out/f'{n}-{k}.webp'
        with Image.open(im)as pic:
            assert list(pic.size)==d['size'] and pic.mode=='RGB'
            if not target.exists():pic.save(target,method=4,lossless=True)
            with Image.open(target)as disk:assert disk.convert('RGB').tobytes()==pic.tobytes()
        key='views/'+target.name
        pictures.setdefault(k,dict(frame=d['frame'],size=d['size']))[str(n)]=key
        renders[key]=dict(source=digest,render=d['image'],sha256=sha(target))
def mark(k,crop,ref,after,names):
    src=Path('References/Cockpit-19/DDR-2019-cockpit.jpg')
    with Image.open(src)as pic:native=list(pic.size)
    zone=[144,0,864,648]
    # Use the same empty region in 35. No component existed there.
    loc={35:after,36:after}
    for size,box,picks in [(native,crop,ref),(pictures[k]['size'],zone,after)]:
        x,y,w,h=box
        assert 0<=x<x+w<=size[0] and 0<=y<y+h<=size[1] and w*3==4*h
        assert len(names)==len(picks)and all(0<=u<w and 0<=v<h for u,v in picks)
    guides[k]=dict(photo=str(src),sha256=sha(src),reference=ref,crop=crop,zone=zone,location=loc,names=names)
    pictures[k].update(ref='../../../'+str(src),native=native,reference=ref,crop=crop,location=loc,zone=zone,names=names)
mark('vacant',[96,762,600,450],[[290,133],[174,181],[366,358]],
     [[435,212],[266,365],[485,487]],['loop area','left webbing','cushion field'])
mark('loop',[295,832,192,144],[[91,29],[58,66],[114,93]],
     [[429,138],[266,273],[498,402]],['top of arc','left turn','right end'])
assert len(poses)==19 and len(renders)==38
(dest/'views.js').write_text('const pictures='+json.dumps(pictures,indent=1)+';\n')
(dest/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,guides=guides,
    pack=sha(__file__),view_record=sha(dest/'views.js'),comparisons=len(pictures),
    limit='Two crops of one vacant DDR image. Scale and angle chosen by eye. The 35 picks indicate the empty area corresponding to 36. The seat, straps and central fitting differ.'),indent=1)+'\n')
print('Paired',len(poses),len(renders),len(guides))
