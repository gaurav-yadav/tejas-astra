"""Produce one synchronised two-view film on the selected 32.
Render both ranges with angles.py. Each uses 1088 5 with -- filmin
and hold:25-145 or -- filmout and canopyR:25-145. Package from the root
with project Python -B. --test N makes a scratch-only prefix.
"""
from pathlib import Path
import argparse,sys,hashlib,subprocess,json
import numpy as np
from PIL import Image,ImageDraw
here=Path(__file__).resolve().parent
motion=here.parents[2]/'motion'
sys.path.insert(0,str(motion/'combined'))
from film import ffprobe
from decode import decode
arg=argparse.ArgumentParser()
arg.add_argument('--test',type=int,default=0)
arg.add_argument('--sheets',action='store_true')
options=arg.parse_args()
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    p.write_text(json.dumps(v,indent=1,ensure_ascii=False)+'\n')
ev=Path('production/evidence/mac-visual-r32')
meta=read(ev/'study.json')
digest=sha(ev/meta['file'])
assert digest==meta['sha256']==read(ev/'reopen.json')['sha256']
raw=Path('.research')/ev.name/'shots'
tmp=raw.parent/'motion'
tmp.mkdir(exist_ok=True)
n=options.test or 121
assert 1<=n<=121
dest=tmp/('test-'+str(n))if options.test else ev
dest.mkdir(exist_ok=True)
first=25
frames=list(range(first,first+n))
layout=['seat','outside']
w,h=1088,612
angles={'seat':('filmin','hold'),'outside':('filmout','canopyR')}
def original(track,f):
    name,stem=angles[track]
    return raw/name/f'{stem}-{f:04}.png'
def inspect():
    poses={};sources={t:[] for t in layout}
    folder=tmp/(f'proof-{n}' if options.test else 'sheets')
    folder.mkdir(exist_ok=True)
    for index,f in enumerate(frames):
        cell=index%20
        if cell==0:
            sheet=Image.new('RGB',(2*752,10*229),(13,21,27))
            draw=ImageDraw.Draw(sheet)
            start=f
        r,c=divmod(cell,2)
        x,y=c*752,r*229
        for j,t in enumerate(layout):
            p=original(t,f)
            d=read(p.with_suffix('.json'))
            assert d.pop('frame')==f and d.pop('source')==digest
            assert d['lens']==angles[t][1] and d['samples']==5
            assert d['size']==[w,h] and not d['tanks'] and d['light']=='day'
            assert d['lenses']==sha(here/'angles.py') and d['capture']==sha(motion/'capture.py')
            assert d['views']==sha(motion.parent/'cockpit/views.py')
            if t=='seat':
                assert d['projection']=='PERSP' and d['angles']==[-32,20,102]
                assert np.allclose(d['eye'],np.array(d['transform'])[:3,3],atol=2e-6)
            else:
                assert d['projection']=='ORTHO' and abs(d['span']-2.86)<1.e-5
            assert d.pop('image')==sha(p)
            sources[t].append(sha(p))
            if t not in poses:poses[t]=d
            for k,v in d.items():
                if k=='transform':assert np.allclose(v,poses[t][k],atol=2e-6)
                else:assert poses[t][k]==v,k
            with Image.open(p)as im:
                assert im.size==(w,h) and im.mode=='RGB'
                im.thumbnail((371,209),Image.Resampling.LANCZOS)
                sheet.paste(im,(x+j*374,y))
        draw.text((x+4,y+209),f'{f}   seat / exterior',fill='white')
        if cell==19 or f==frames[-1]:
            sheet.crop((0,0,1504,229*(1+r))).save(folder/f'{start:04d}-{f:04d}.jpg',quality=91)
    print('Verified',n,'frames from each side',flush=True)
    return sources,poses
def encode(k):
    output=tmp/(k+'.mp4')
    args=['ffmpeg','-nostdin','-y','-loglevel','error','-threads','1','-framerate','24','-f','rawvideo',
          '-pixel_format','rgb24','-video_size',f'{w*2}x{h}','-i','pipe:0','-filter_threads','2','-vf',
          'scale=iw:ih:flags=bicubic+accurate_rnd:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
          '-an','-c:v','libx264','-threads','3','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-crf','13','-g','12','-keyint_min','1','-pix_fmt','yuv420p',
          '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv','-movflags','+faststart',
          '-map_metadata','-1','-frames:v',str(n),str(output)]
    with subprocess.Popen(args,stdin=subprocess.PIPE)as app:
        try:
            for f in frames if k=='forward' else reversed(frames):
                view=Image.new('RGB',(w*2,h))
                for j,t in enumerate(layout):
                    image=original(t,f)
                    assert sha(image)==hashes[t][f-first]
                    with Image.open(image)as im:view.paste(im,(j*w,0))
                app.stdin.write(view.tobytes())
            app.stdin.close()
            assert app.wait()==0
        finally:
            if app.poll()is None:app.kill()
    spec=ffprobe(output,2*w,h,n)
    output.replace(dest/output.name)
    return spec
hashes,cameras=inspect()
if options.sheets:sys.exit(0)
save(dest/'film-frames.json',dict(source=digest,cameras=cameras,frames=frames,sha256=hashes))
files={k:encode(k)for k in ('forward','reverse')}
save(dest/'film.json',dict(source=digest,rate=24,frames=n,layout=layout,cell=[w,h],files=files,scene_frames=frames,
                       encoder=sha(Path(__file__)),registration=sha(dest/'film-frames.json'),preview=bool(options.test)))
results={k:decode(dest/(k+'.mp4'),first,n,24,layout,2,[w,h],original,hashes)for k in files}
save(dest/'decode.json',dict(source=digest,encode=sha(dest/'film.json'),decoder=sha(motion/'combined/decode.py'),
    results=results,limit='Half-size RGB comparisons to verify frame transfer and pairing. Physical contact and appearance need separate review.'))
