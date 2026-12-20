"""Two matching sets of renders, plus references that stay on disk.
Full frame and close-up use the same camera. For the fitted obliques
the rim column is computed separately for each model and pose. The
photograph column and each side profile use independent visual picks.
"""
from pathlib import Path
import hashlib,json
from PIL import Image
here=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
read=lambda f:json.loads(Path(f).read_text())
base=Path('production/evidence')
dest=base/'mac-visual-r39'
out=dest/'views'
out.mkdir(exist_ok=True)
fit=dest/'poses.json'
table=read(fit)
assert sha(here/'angles.py')==table['script']
assert sha(base/'mac-visual-r37/front-poses.json')==table['prior']
sections='v08 v07 both top whole under below sideR sideL acrossR acrossL lowerR lowerL crossR crossL aboveL aboveR belowL belowR'.split()
tags=dict(meena='meena',singapore='singapore',taxi='v06',ahead='v05',early='aw04',parked='open')
other={'up':'meena-up','down':'meena-down'}
profiles={'v07':('30',[0,262,3661,1635]),'v08':('34',[525,190,3315,1574])}
poses={};pictures={};renders={};origins={};guides={};probe={}
reg=base/'P5-r04/registration.json'
for n in (38,39):
    name=f'mac-visual-r{n}'
    folder=base/name
    study=read(folder/'study.json')
    digest=sha(folder/study['file'])
    assert digest==study['sha256']==read(folder/'reopen.json')['sha256']
    if n==39:
        assert study['direct_parent_sha256']==origins[38]
        assert read(dest/'root-check.json')['source']==digest
    origins[n]=digest
    bank=read(dest/f'band-{n}.json')
    assert bank['source']==digest and bank['poses']==sha(fit) and bank['script']==sha(here/'band.py')
    probe[n]=bank['views']
    for k in [*sections,*tags,*other]:
        if k in tags:parts=['detail','full']
        elif k in profiles:parts=['art','full']
        elif k in other:parts=['detail']
        else:parts=['art']
        for part in parts:
            perspective=k in tags or k in other
            if perspective:
                tag='root'
                label=(tags.get(k)or other[k])+'-'+part
            elif part=='full':
                tag='profile'
                label=k+'-full'
            else:
                tag='shoulder'
                label=k
            folder=Path('.research')/name/'shots'/tag
            f,=list(folder.glob(label+'-*.json'))
            d=read(f)
            im=f.with_suffix('.png')
            assert d['source']==digest and d['image']==sha(im)
            assert d['setup']==sha(here.parents[2]/'motion/capture.py')
            assert d['samples']==8
            if perspective:
                key=tags.get(k,'meena')
                data=table['views'][key]
                assert d['projection']=='PERSP' and d['key']==key and d['view']==part
                assert d['poses']==sha(fit) and d['script']==sha(here/'shoot.py')
                assert d['frame']==data['frame'] and d['tanks']==data['tanks']
                assert d['max_camera_transfer_native_px']<.14
                assert d['mode']==(k if k in other else 'weighted')
                assert d['span']==(data['local']if part=='detail'else [0,0,*data['size']])
            else:
                assert d['projection']=='ORTHO'and d['lens']==k
                if k in profiles:assert d['registration']==sha(reg)
                if part=='full':
                    assert d['crop']==profiles[k][1] and d['script']==sha(here/'full.py')
                    assert d['detail']==renders[pictures[k][str(n)]]['render']
                else:assert d['script']==sha(here/'plates.py')
            match={a:b for a,b in d.items()if a not in ('image','source','detail')}
            assert match==poses.setdefault(label,match),(label,n)
            target=out/f'{n}-{label}.webp'
            with Image.open(im)as pic:
                assert list(pic.size)==d['size'] and pic.mode=='RGB'
                if not target.exists():pic.save(target,method=4,lossless=True)
                with Image.open(target)as disk:assert disk.convert('RGB').tobytes()==pic.tobytes()
            path='views/'+target.name
            record=pictures.setdefault(k,dict(frame=d['frame'],size=d['size']))
            if part=='full':record=record.setdefault('full',dict(size=d['size']))
            record[str(n)]=path
            renders[path]=dict(source=digest,render=d['image'],sha256=sha(target),pose=label)
def mark(k,src,native,crop,points,names,loc,band):
    with Image.open(src)as pic:assert list(pic.size)==native
    x,y,w,h=crop
    ref=[[u-x,v-y]for u,v in points]
    a=pictures[k]
    zone=[0,0,*a['size']]
    full=a['full']
    sx,sy=[q/p for p,q in zip(native,full['size'])]
    full['location']={n:[[round(sx*(x+u*w/a['size'][0]),2),round(sy*(y+v*h/a['size'][1]),2)]
                         for u,v in pts]for n,pts in loc.items()}
    for box,picks in [(crop,ref),(zone,loc[38]),(zone,loc[39])]:
        assert len(names)==len(picks)and all(0<=u<box[2]and 0<=v<box[3]for u,v in picks),(k,picks)
    guides[k]=dict(photo=str(src),sha256=sha(src),reference=ref,crop=crop,zone=zone,location=loc,
        names=names,full=full['location'],band=band)
    a.update(ref='../../../'+str(src),native=native,reference=ref,crop=crop,location=loc,zone=zone,names=names)
# Visually selected columns in native pictures. The four starboard picks
# repeat the photo columns of 37. No model marker has been transferred.
columns={'meena':[849,344,393,557],'singapore':[617,356,376,435],
        'taxi':[1976,848,1008,1430],'ahead':[1641,798,957,1379],
        'early':[1797,1128,1205,1451],'parked':[604,425,459,538]}
for k,(u,a,b,c)in columns.items():
    key=tags[k]
    frame=table['views'][key]
    src=Path('References')/frame['photo']
    assert sha(src)==frame['photo_sha256']
    band={'native':[u,a,b,c],'ratio':round((b-a)/(c-b),3)}
    marks={}
    x,y,w,h=frame['local']
    W,H=pictures[k]['size']
    for n,q in probe.items():
        t=q[key]['weighted']
        assert t['visible']and t['upper_hit'].startswith('Lip_')and t['lower_hit'].startswith('Lip_')
        column,edge,top,foot=t['native']
        band[n]=t
        marks[n]=[[round((column-x)*W/w,2),round((v-y)*H/h,2)]for v in (edge,top,foot)]
    mark(k,src,frame['size'],frame['local'],[(u,v)for v in (a,b,c)],
         ['Wing underside','Top lip','Lower lip'],marks,band)
# Independent picks at the wing point, intake contour and aft display mark.
manual={
 'v08':([(2530,1026),(2106,1248),(1356,861)],['Root tip','Top of intake','Body grille'],
        [[712,302],[557,351],[291,248]],[[712,302],[544,379],[291,248]]),
 'v07':([(958,1178),(447,1378),(667,1088)],['Root tip','Top lip','Red arc'],
        [[340,304],[159,355],[217,278]],[[340,304],[169,378],[217,278]])}
for k,(t,crop)in profiles.items():
    src=Path(f'References/AviationWall/AW_00-{t}.jpg')
    pts,names,old,new=manual[k]
    mark(k,src,[3840,2160],crop,pts,names,{38:old,39:new},None)
assert len(poses)==35 and len(renders)==70 and len(pictures)==27
(dest/'views.js').write_text('const pictures='+json.dumps(pictures,indent=1)+';\n')
(dest/'captures.json').write_text(json.dumps(dict(sources=origins,images=renders,poses=poses,guides=guides,
    pack=sha(__file__),view_record=sha(dest/'views.js'),comparisons=len(pictures),
    limit='Six perspective and two orthographic photo matches. Plus two altered Meena fits and 17 inspection pairs. The eight full frames are separate renders from the same setup. Ratios compare estimated photo edges with projected art turns. Camera uncertainty, lighting and different variants limit interpretation.'),indent=1)+'\n')
print('Paired',len(poses),len(renders),len(guides))
