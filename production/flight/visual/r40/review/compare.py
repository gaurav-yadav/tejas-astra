"""Visual 40. Saved models on either side of a temporary alternate
layout on 39. Store each full image losslessly. No reference frames.
"""
from pathlib import Path
import hashlib,json
from PIL import Image
here=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ev=Path('production/evidence')
dest=ev/'mac-visual-r40'
out=dest/'views'
out.mkdir(exist_ok=True)
keys={
    'transit':'near-low-day-289','down':'near-low-day-1','up':'near-low-day-373',
    'head':'near-centre-day-1','drop':'near-lower-day-1','lowR':'near-lowR-day-373',
    'lowL':'near-lowL-day-259','first':'near-low-day-314','second':'near-right-day-491',
    'high':'near-higher-day-545','left':'near-left-day-373','dim':'near-centre-dim-289',
    'split':'near-low-dim-259','panel':'panel-centre-day-289','seat':'forward-centre-day-373',
    'chin':'chin-low-day-289','lower':'panel-lower-day-1','right':'panel-lowR-day-373',
    'panelDim':'panel-centre-dim-289','brief':'forward-low-day-259',
    'seatDim':'forward-centre-dim-1','level':'level-eye-centre-day-373'}
alternates=('transit','head','lowR','panel','seat','chin')
spectra={}
grip={}
for n in (39,40):
    path=ev/f'mac-visual-r{n}'
    study=read(path/'study.json')
    live=sha(path/study['file'])
    assert live==study['sha256']==read(path/'reopen.json')['sha256']
    image=read(path/'reopen.json')['packed']['TEST FLIGHT • centre']
    grip[n]=read(dest/f'grip-{n}.json')
    assert grip[n]['script']==sha(here/'grip.py')and grip[n]['source']==live
    assert grip[n]['art']==image
    if n==40:assert study['direct_parent_sha256']==spectra[39]['study']
    spectra[n]=dict(study=live,art=image)
for variant in ('column','strip'):
    info=read(Path('.research/mac-visual-r40')/('art-'+variant)/'manifest.json')
    assert info['layout']==sha(here/'layout.js') and info['variant']==variant
    assert info['samples']==read(dest/'manifest.json')['samples']
    spectra[variant]=dict(study=spectra[39]['study'],art=info['centre']['sha256'])
assert spectra['column']['art']==spectra[40]['art']
poses={}
photos={}
shots={}
alternate={}
for key,stem in keys.items():
    near=stem.startswith('near-')
    item=photos.setdefault(key,dict(near=near,plates={}))
    for n in ([39,40,'strip','column']if key in alternates else [39,40]):
        packed=isinstance(n,int)
        owner=n if packed else 39
        folder='faces40'if near and packed else 'options40'if near else 'atseat40'
        name=('packed'if packed else n)+'-'+stem
        path=Path(f'.research/mac-visual-r{owner}/shots')/folder/(name+'.json')
        d=read(path)
        file=path.with_suffix('.png')
        assert d['capture']==sha(here/'see.py') and d['setup']==sha(here.parents[2]/'motion/capture.py')
        assert d['reference']==sha(here.parents[2]/'cockpit/views.py')
        assert d['layout']==('packed'if packed else n)
        assert d['image']==sha(file) and d['art']==spectra[n]['art']and d['source']==spectra[n]['study']
        assert name==f"{d['layout']}-{d['view']}-{d['eye']}-{d['light']}-{d['frame']}"
        assert d['size']==([544,544] if near else [1280,720])and d['samples']==(6 if near else 7)
        pose={k:v for k,v in d.items()if k not in ['layout','source','image','art']}
        assert poses.setdefault(key,pose)==pose
        item.update({k:d[k]for k in ['size','view','eye','frame','light','offset']})
        if n=='column':
            saved=out/f'40-{key}.webp'
            with Image.open(file)as im,Image.open(saved)as other:
                a=im.convert('RGB').tobytes()
                b=other.convert('RGB').tobytes()
                alternate[key]=dict(audition=d['image'],equal_saved_rgb=a==b)
            continue
        target=out/f'{n}-{key}.webp'
        with Image.open(file)as im:
            assert im.mode=='RGB'and list(im.size)==d['size']
            if not target.exists():im.save(target,method=4,lossless=True)
            with Image.open(target)as q:assert q.convert('RGB').tobytes()==im.tobytes()
        item['plates'][n]='views/'+target.name
        shots[target.name]=dict(source=d['source'],render=d['image'],art=d['art'],sha256=sha(target),pose=key)
    f=str(item['frame'])
    assert f in grip[39]['results'] and f in grip[40]['results']
    q1,q2=[grip[v]['results'][f]for v in (39,40)]
    assert q1['tile']==q2['tile'] and q1['state']==q2['state']
    eye=item['eye']
    item['state']=[q1['state'][k]for k in ('left','nose','right')]
    for n,sample in ((39,q1),(40,q2)):
        counts=sample['poses'][eye]
        item[n]=[[counts[k+'_word']['blocked'],counts[k+'_word']['printed']]for k in ('left','nose','right')]
assert len(photos)==22 and len(shots)==50
record=dict(poses=poses,images=shots,sources=spectra,alternate=alternate,packer=sha(Path(__file__)),
    note='The paired images show actual saved copies. Strip and column auditions replace one image temporarily in a process on 39. Only the strip audition is needed alongside the saved pair in the viewer. Coverage refers to sightlines from the same position, independent of a given viewport crop.')
(dest/'views.js').write_text('const pictures='+json.dumps(photos,indent=1)+';\n')
(dest/'captures.json').write_text(json.dumps(record,indent=1)+'\n')
print(len(photos),len(shots),'audition repeats',sum(i['equal_saved_rgb']for i in alternate.values()))
