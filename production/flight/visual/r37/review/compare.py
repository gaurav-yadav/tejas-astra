"""Pack the before / after comparison. Keep the photographs local.
Markers are visual picks, not calibrated stations. No source photo crop is
baked into the comparison. The model details are separate full renders.
"""
from pathlib import Path
import hashlib,json
from PIL import Image
here=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(Path(f).read_text())
base=Path('production/evidence')
dest=base/'mac-visual-r37'
out=dest/'views'
out.mkdir(exist_ok=True)
fit=dest/'front-poses.json'
table=read(fit)
assert sha(here/'front/fit.py')==table['script']
sections='nearR nearL crossR crossL lowerR lowerL frontR frontL displayR displayL behindR behindL'.split()
bank=['v05','v06']
tags=dict(taxi='v06',ahead='v05',early='aw04',parked='open')
poses={};pictures={};renders={};origins={};guides={}
for n in (36,37):
    name=f'mac-visual-r{n}'
    folder=base/name
    study=read(folder/'study.json')
    digest=sha(folder/study['file'])
    assert digest==study['sha256']==read(folder/'reopen.json')['sha256']
    if n==37:assert study['direct_parent_sha256']==origins[36] and table['source']==digest
    origins[n]=digest
    for k in [*sections,*bank,*tags]:
        junction=k in tags
        tag='junction'if junction else ('cheekbank'if k in bank else 'cheekcheck')
        folder=Path('.research')/name/'shots'/tag
        for part in (['detail','full'] if junction else ['art']):
            label=tags[k]+'-'+part if junction else k
            f,=list(folder.glob(label+'-*.json'))
            d=read(f)
            im=f.with_suffix('.png')
            assert d['source']==digest and d['image']==sha(im)
            assert d['setup']==sha(here.parents[2]/'motion/capture.py')
            if junction:
                data=table['views'][tags[k]]
                assert d['projection']=='PERSP' and d['key']==tags[k] and d['view']==part
                assert d['poses']==sha(fit) and d['script']==sha(here/'front/shoot.py')
                assert d['samples']==8 and d['frame']==data['frame'] and d['tanks']==data['tanks']
                assert d['max_camera_transfer_native_px']<.1
                assert d['span']==(data['local']if part=='detail'else [0,0,*data['size']])
            else:
                assert d['projection']=='ORTHO' and d['lens']==k and d['samples']==7
                assert d['script']==sha(here.parents[1]/'r36/review/cheeks.py')
                if k in bank:assert d['registration']==sha(base/'P5-r04/registration.json')
            match={a:b for a,b in d.items()if a not in ('image','source')}
            assert match==poses.setdefault(label,match),(label,n)
            target=out/f'{n}-{label}.webp'
            with Image.open(im)as pic:
                assert list(pic.size)==d['size'] and pic.mode=='RGB'
                if not target.exists():pic.save(target,method=4,lossless=True)
                with Image.open(target)as disk:assert disk.convert('RGB').tobytes()==pic.tobytes()
            key='views/'+target.name
            record=pictures.setdefault(k,dict(frame=d['frame'],size=d['size']))
            if part=='full':record=record.setdefault('full',dict(size=d['size']))
            record[str(n)]=key
            renders[key]=dict(source=digest,render=d['image'],sha256=sha(target),pose=label)
def mark(k,photo,past,now,photo_band,art_band):
    data=table['views'][tags[k]]
    src=Path('References')/data['photo']
    with Image.open(src)as pic:native=list(pic.size)
    assert native==data['size']and data['photo_sha256']==sha(src)
    crop=data['local']
    x,y,w,h=crop
    ref=[[u-x,v-y]for u,v in photo]
    a=pictures[k]
    zone=[0,0,*a['size']]
    loc={36:past,37:now}
    full=a['full']
    sx,sy=[q/p for p,q in zip(native,full['size'])]
    full['location']={n:[[round(sx*(x+u*w/a['size'][0]),2),round(sy*(y+v*h/a['size'][1]),2)]
                         for u,v in pts]for n,pts in loc.items()}
    names=['Mouth roof','Mark within the gap','Lower tip']
    for box,picks in [(crop,ref),(zone,past),(zone,now)]:
        assert len(names)==len(picks)and all(0<=u<box[2] and 0<=v<box[3]for u,v in picks)
    def height(pt):
        column,edge,roof,floor=pt
        assert floor>roof>edge
        return dict(x=column,underside=edge,lip=roof,base=floor,ratio=round((roof-edge)/(floor-roof),3))
    band=dict(photo_native=height(photo_band),render_detail=height(art_band),
        limits='Hand-picked vertical of the bright inner rim near the upper arc. Shadow and view change the apparent edges. Do not infer a scale factor.')
    guides[k]=dict(photo=str(src),sha256=sha(src),reference=ref,crop=crop,zone=zone,location=loc,
        names=names,full=full['location'],band=band)
    a.update(ref='../../../'+str(src),native=native,reference=ref,crop=crop,location=loc,zone=zone,names=names)
# Native photo coordinates. The 36 gap is empty. Its pin 2 indicates
# the corresponding region. The rim itself was retained in both models.
mark('taxi',[[1976,1008],[2110,1306],[2174,1441]],
    [[275,270],[469,482],[656,679]],[[275,270],[471,484],[492,737]],
    [1976,848,1008,1430],[275,222,270,707])
mark('ahead',[[1641,957],[1736,1268],[1789,1393]],
    [[147,251],[339,463],[566,653]],[[147,251],[348,463],[384,713]],
    [1641,798,957,1379],[147,208,251,687])
mark('early',[[1797,1205],[1842,1383],[1911,1469]],
    [[303,202],[503,407],[699,583]],[[303,202],[504,407],[542,644]],
    [1797,1128,1205,1451],[303,162,202,614])
mark('parked',[[604,459],[640,514],[648,538]],
    [[275,290],[428,440],[594,576]],[[275,290],[434,440],[464,625]],
    [604,425,459,538],[275,245,290,616])
assert len(poses)==22 and len(renders)==44 and len(pictures)==18
(dest/'views.js').write_text('const pictures='+json.dumps(pictures,indent=1)+';\n')
(dest/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,guides=guides,
    pack=sha(__file__),view_record=sha(dest/'views.js'),comparisons=len(pictures),
    limit='Four approximate perspective matches. The lower marks are indistinct in several photographs and absent in 36. Four other model pairs are shown via the full-frame toggle. Orthographic views are separate inspection aids.'),indent=1)+'\n')
print('Paired',len(poses),len(renders),len(guides))
