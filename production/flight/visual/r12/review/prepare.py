"""Pack original model renders. All source photography stays in local References."""
from pathlib import Path
import json, hashlib, subprocess, sys

from PIL import Image

import match

root=Path.cwd()
p=root/'production/evidence/mac-visual-r12'
prev=p.with_name('mac-visual-r11')
target=p/'views'
target.mkdir(exist_ok=True)
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
log={k:json.loads((base/'study.json').read_text()) for k,base in [('r11',prev),('r12',p)]}
for k,entry in log.items():assert sha((prev if k=='r11' else p)/entry['file'])==entry['sha256']
base=root/'.research/mac-visual-r12'
clips={'A':'film','hingeR':'clean'}


def source(tag,k,f,rev='r12'):
    path=(base if rev=='r12' else base.with_name('mac-visual-r11'))/'shots'/tag/f'{k}-{f:04d}.png'
    meta=json.loads(path.with_suffix('.json').read_text())
    assert sha(path)==meta['image'] and log[rev]['sha256']==meta['source'] and f==meta['frame']
    if tag=='clean':
        assert meta['persistence']==False and meta['wrapper']==sha(Path(__file__).with_name('fresh.py'))
    return path,meta


def still(tag,k,f,rev='r12'):
    path,meta=source(tag,k,f,rev)
    name=f'{rev}-{k}-{f}.webp'
    dest=target/name
    with Image.open(path) as im:im.save(dest,quality=96,method=5)
    return dict(file='views/'+name,digest=sha(dest),**meta)


def footage(k):
    frames=[source(clips[k],k,f)[1] for f in range(25,146)]
    target_file=target/(k+'.mp4')
    if not target_file.exists():
        subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','2','-framerate','24',
          '-start_number','25','-i',str(base/'shots'/clips[k]/(k+'-%04d.png')),'-an',
          '-frames:v','121','-c:v','libx264','-threads','3','-pix_fmt','yuv420p',
          '-g','12','-crf','15','-preset','slow','-movflags','+faststart',str(target_file)],check=True)
    result=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
       '-count_frames','-show_entries','stream=nb_read_frames,r_frame_rate,width,height','-of','json',
       str(target_file)]))['streams'][0]
    assert result['nb_read_frames']=='121' and result['r_frame_rate']=='24/1'
    assert all([result['width'],result['height']]==f['size']for f in frames)
    return dict(file='views/'+target_file.name,digest=sha(target_file),decoded=result,first=frames[0],
                images=[f['image'] for f in frames])


def pack():
    names=['A','B','C','bengaluru','guide17']
    pins={}
    for revision in ('r11','r12'):
        z=json.loads((base/'fits'/('mac-visual-'+revision+'-projection.json')).read_text())
        assert z['sha256']==log[revision]['sha256']
        pins[revision]=z['views']
    sources={'A':'Motion-19/LA5014_343.40.png','B':'Motion-19/LA5015_096.40.png',
             'C':'Motion-19/Tribune-2026_08.28.png','bengaluru':'Cockpit-19/Bengaluru-2021-open.jpg',
             'guide17':'IAF_2024_LA5022_open.jpg'}
    close={103:'343.90',109:'344.10',115:'344.30',121:'344.50',129:'344.90',137:'345.10',145:'345.50'}
    frames={}
    items={}
    for k in names:
        for f in ([73,*close] if k=='A' else [73]):
            stem=k+str(f)
            a=still('matchbase',k,f,'r11')
            b=still('final',k,f)
            assert a['size']==b['size']
            assert max(abs(u-v)for m,n in zip(a['camera'],b['camera'])for u,v in zip(m,n))<1.e-6
            photo=sources[k] if f==73 else 'Motion-19/LA5014_'+close[f]+'.png'
            local=root/'References'/photo
            with Image.open(local) as im:dimensions=im.size
            item=dict(lens=k,frame=f,photo='../../../References/'+photo,original=dimensions,
                      crop=pins['r12'][k]['crop'],old=a['file'],new=b['file'])
            if f==73:
                before,after=pins['r11'][k],pins['r12'][k]
                item['marks']=[[*after['source_rim'],*after['source_bow']],
                    [*before['model_rim'][1:],*before['model_bow'][1:]],
                    [*after['model_rim'][1:],*after['model_bow'][1:]]]
                item['gap']=[after['source_gap'],before['model_gap'],after['model_gap']]
            else:item['time']=close[f]
            frames[stem]=dict(r11=a,r12=b,photo_sha256=sha(local))
            items[stem]=item
    more=[]
    for tag,k,series in [] if 'pairs-only' in sys.argv else [('clean','glassR',[1,48,97,121,145]),('clean','hingeL',[1,48,73,121]),
           ('clean','head',[1,48,73,121]),('detailf','forward',[1,48,73]),
           ('detailf','turn-L',[73]),('detailf','turn-R',[73])]:
        for f in series:more.append(still(tag,k,f))
    fits={}
    for k,conf in match.CASES.items():
        x=match.fit(k)
        fits[k]=dict(file=conf[0],long_lens_estimate=x.tolist(),
           stationary_picks=conf[2],residuals=(match.project(x,match.ANCHOR)-conf[2]).round(1).tolist())
    if 'pairs-only' in sys.argv:
        (base/'pairs-only.json').write_text(json.dumps(items,indent=1)+'\n')
        print('Ready to check',len(items),'pairs')
        return
    saved=dict(sources={k:v['sha256']for k,v in log.items()},stationary_fits=fits,
               pairs=frames,still_checks=more,clips={k:footage(k) for k in clips})
    (p/'captures.json').write_text(json.dumps(saved,indent=1)+'\n')
    (p/'views.js').write_text('// Model renders and local photographic landmarks.\nconst VIEWS='+
                              json.dumps(items,indent=1)+';\n')
    print(len(items),'comparisons',len(more),'added views',[(k,v.get('gap'))for k,v in items.items()if f'{73}' in k])


if __name__=='__main__':
    if len(sys.argv)>1 and 'pairs-only' not in sys.argv:
        for view in sys.argv[1:]:print(view,footage(view)['decoded'])
    else:pack()
