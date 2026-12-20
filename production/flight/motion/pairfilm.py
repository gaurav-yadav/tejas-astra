"""Decode and compare paired art revisions under identical camera paths.
Run from project root with project Python -B and study number 43 or 44.
Use --test N for a scratch prefix, or --sheets for contact sheets alone.
Input is from visual/r43/review/turn.py or visual/r44/review/angles.py.
"""
from pathlib import Path
import argparse,sys,hashlib,subprocess,json,math
import numpy as np
from PIL import Image,ImageDraw
motion=Path(__file__).resolve().parent
sys.path.insert(0,str(motion/'combined'))
from film import ffprobe
from decode import decode
ap=argparse.ArgumentParser()
ap.add_argument('study',type=int,choices=(43,44))
ap.add_argument('--test',type=int,default=0)
ap.add_argument('--sheets',action='store_true')
args=ap.parse_args()
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=1,ensure_ascii=False)+'\n')
current=args.study
turn=current==43
prev=current-1
pair=[prev,current]
here=motion.parent/'visual'/f'r{current}'/'review'
def evidence(n):return Path(f'production/evidence/mac-visual-r{n}')
def work(n):return Path('.research')/evidence(n).name
hashes={}
for number in pair:
    folder=evidence(number)
    info=read(folder/'study.json')
    assert sha(folder/info['file'])==info['sha256']==read(folder/'reopen.json')['sha256']
    hashes[number]=info['sha256']
assert info['direct_parent_sha256']==hashes[prev]
tmp=work(current)/'motion'
tmp.mkdir(exist_ok=True)
first,last,w,h=(1,121,864,486)if turn else(349,445,800,450)
n=args.test or last-first+1
assert 1<=n<=last-first+1
frames=list(range(first,first+n))
dest=tmp/('test-'+str(n))if args.test else evidence(current)
dest.mkdir(exist_ok=True)
angles=['look']if turn else['highR','lowL']
recipe={k+str(i):(k,i)for k in angles for i in pair}
layout=list(recipe)
rows=len(angles)
def original(t,f):
    k,i=recipe[t]
    return work(i)/'shots'/('lookturn' if turn else 'sweep44')/f'{k}-{f:04d}.png'
def verify(d,k,i,f,path):
    assert d.pop('image')==sha(path)
    assert d['size']==[w,h]
    if turn:
        assert d.pop('aircraft')==hashes[i]and d.pop('material')==('M_TJ_V19_MovingGlass'if i==prev else 'M_TJ_V43_MovingGlass')
        assert d['pose']==373 and d['index']==f and d['samples']==16 and d['light']=='hard'and d['gloss']
        assert d['trajectory']==sha(here/'turn.py') and d['studio']==sha(here/'watch.py')
        assert d['base']==sha(motion/'capture.py') and d['eyes']==sha(motion.parent/'cockpit/views.py')
        c=math.cos(math.pi*((f-1)/120))
        assert np.allclose(d['angles'],(68*c,-10-3*(1-c*c),82),atol=1.e-6)
        assert np.allclose(np.array(d['camera'])[:3,3],d['location'],atol=2.e-6)
    else:
        assert d.pop('source')==hashes[i]and d['kind']==k and d['frame']==f and d['samples']==6
        assert d['camera']==sha(here/'angles.py')and d['studio']==sha(motion/'capture.py')
        assert d['projection']=='ORTHO'and d['clean']and not d['raking']
    return d
def inspect():
    poses={};sources={t:[]for t in layout}
    folder=tmp/(f'proof-{n}'if args.test else 'sheets')
    folder.mkdir(exist_ok=True)
    for index,f in enumerate(frames):
        cell=index%(20//rows)
        if cell==0:
            sheet=Image.new('RGB',(2*752,10*229),(13,21,27))
            draw=ImageDraw.Draw(sheet)
            start=f
        row,col=divmod(cell,2)
        for j,t in enumerate(layout):
            r,b=divmod(j,2)
            x,y=col*752,(row*rows+r)*229
            p=original(t,f)
            k,i=recipe[t]
            d=verify(read(p.with_suffix('.json')),k,i,f,p)
            if i==prev:poses.setdefault(k,[]).append(d)
            else:assert d==poses[k][-1],(t,f)
            sources[t].append(sha(p))
            with Image.open(p)as im:
                assert im.size==(w,h)and im.mode=='RGB'
                im.thumbnail((371,209),Image.Resampling.LANCZOS)
                sheet.paste(im,(x+b*374,y))
            if b:draw.text((x+4,y+209),f'{f}   {k}   {prev} / {current}',fill='white')
        if cell==20//rows-1 or f==frames[-1]:
            sheet.crop((0,0,1504,229*rows*(1+row))).save(folder/f'{start:04d}-{f:04d}.jpg',quality=93)
    print('Verified',n,'pairs for each of',angles,flush=True)
    return sources,poses
def encode(k):
    output=tmp/(k+'.mp4')
    args=['ffmpeg','-nostdin','-y','-loglevel','error','-threads','1','-framerate','24','-f','rawvideo',
          '-pixel_format','rgb24','-video_size',f'{w*2}x{h*rows}','-i','pipe:0','-filter_threads','2','-vf',
          'scale=iw:ih:flags=bicubic+accurate_rnd:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
          '-an','-c:v','libx264','-threads','3','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709',
          '-crf','12','-g','12','-keyint_min','1','-pix_fmt','yuv420p',
          '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv','-movflags','+faststart',
          '-map_metadata','-1','-frames:v',str(n),str(output)]
    with subprocess.Popen(args,stdin=subprocess.PIPE)as app:
        try:
            for f in frames if k=='forward' else reversed(frames):
                view=Image.new('RGB',(w*2,h*rows))
                for j,t in enumerate(layout):
                    image=original(t,f)
                    assert sha(image)==files[t][f-first]
                    with Image.open(image)as im:view.paste(im,(j%2*w,j//2*h))
                app.stdin.write(view.tobytes())
            app.stdin.close()
            assert app.wait()==0
        finally:
            if app.poll()is None:app.kill()
    spec=ffprobe(output,2*w,h*rows,n)
    output.replace(dest/output.name)
    return spec
files,cameras=inspect()
if args.sheets:sys.exit(0)
save(dest/'film-frames.json',dict(sources=hashes,cameras=cameras,index=frames,sha256=files))
specs={k:encode(k)for k in ('forward','reverse')}
save(dest/'film.json',dict(sources=hashes,rate=24,frames=n,layout=layout,cell=[w,h],files=specs,
     sequence=frames,scene_frames=[373]*n if turn else frames,
     encoder=sha(Path(__file__)),registration=sha(dest/'film-frames.json'),preview=bool(args.test)))
result={k:decode(dest/(k+'.mp4'),first,n,24,layout,2,[w,h],original,files)for k in specs}
save(dest/'decode.json',dict(sources=hashes,encode=sha(dest/'film.json'),decoder=sha(motion/'combined/decode.py'),
    results=result,limit='Half-size RGB check for ordered transfer and tile pairing. Inspect the moving surfaces separately.'))
