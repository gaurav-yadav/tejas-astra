"""Assemble a single saved revision in scene order and exact reverse.
From project root run with project Python -B, argument scan, nose or cycle.
--test 32 checks a short sequence without publishing. --sheets only
makes the inspection set in project scratch. No Blender writes.
"""
import argparse,sys,hashlib,subprocess,os,json
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'combined'))
from decode import decode
from film import ffprobe
from record import RATE,sha,read,save
arg=argparse.ArgumentParser()
arg.add_argument('track',choices=['scan','nose','cycle'])
arg.add_argument('--test',type=int,default=0)
arg.add_argument('--sheets',action='store_true')
opt=arg.parse_args()
key=opt.track
where=HERE/key
sys.path.insert(0,str(where))
if key=='scan':
    import gaze
    edition=27
    frames=list(range(gaze.START,gaze.END+1))
    w,h,samples=1152,648,6
    def camera(f):return 'scan'
    record={'wrapper':sha(where/'seat.py'),'optics':sha(HERE.parent/'cockpit/views.py'),'path':sha(where/'gaze.py')}
    anchors=[277,305,333,358,373,381,391,419,443,474,491,505]
    group='seatpass'
    angles=[list(gaze.gaze(f))for f in frames]
elif key=='cycle':
    from path30 import shot,CUTS,FRAMES
    edition=30
    frames=list(FRAMES)
    w,h,samples=960,540,5
    record={'wrapper':sha(where/'shoot.py'),'script':sha(where/'path30.py'),
        'optics':sha(HERE.parent/'cockpit/views.py'),'stage':sha(HERE.parent/'visual/r14/review/track.py')}
    anchors=[1,25,49,73,85,122,144,157,181,205,217,241,265,289,315,337,355,373,397,421,445,469,491,517,541,565,577,589,601,625,637,649,657,673]
    group='integrated'
    angles=[]
    def camera(f):return shot(f)[0]
else:
    from takes import FRAMES,SECTIONS,lens as camera
    edition=28
    frames=list(FRAMES)
    w,h,samples=768,432,4
    record={'wrapper':sha(where/'shoot.py'),'takes':sha(where/'takes.py'),
        'near':sha(HERE.parent/'visual/r28/review/near.py'),'stage':sha(HERE.parent/'visual/r14/review/track.py')}
    # near.py executes the r20 studio header, which reassigns stage to
    # the actual r14 track script. Preserve the extra source here as well.
    anchors=[145,157,181,193,205,217,241,256,270,289,307,324,337,469,482,504,517,541,565,577,589,601,645,657]
    group='rollout'
    angles=[]
record['capture']=sha(HERE/'capture.py')
assert len(frames)==len(set(frames)) and frames==sorted(frames)
assert 0<=opt.test<=len(frames)
if opt.test:frames=frames[:opt.test]
count=len(frames)
assert count>0
rev='mac-visual-r'+str(edition)
base=Path('production/evidence')
study=base/rev
saved=read(study/'study.json')
digest=saved['sha256']
assert saved['revision']==rev and digest==sha(study/saved['file'])==read(study/'reopen.json')['sha256']
work=Path('.research')/rev
raw=work/'shots'/group
temp=work/(key+'-reel')
temp.mkdir(exist_ok=True)
dest=(temp/f'test-{count}' if opt.test else base/f'mac-{key}-{edition}')
out=temp/('sheets-'+str(count)if opt.test else 'sheets')
out.mkdir(exist_ok=True)
captures={}
def path(n):
    f=frames[n-1]
    return raw/f'{camera(f)}-{f:04}.png'
ref={}
def check(n):
    f=frames[n-1]
    p=path(n)
    d=read(p.with_suffix('.json'))
    assert d['source']==digest and d['frame']==f and d['image']==sha(p),p
    assert d['lens']==camera(f) and d['light']=='day' and not d['tanks']
    assert d['size']==[w,h] and d['samples']==samples
    assert all(d[k]==v for k,v in record.items()),(p,d,record)
    if key=='scan':
        assert d['projection']=='PERSP' and d['gaze']==angles[n-1]
        assert np.allclose(np.array(d['transform'])[:3,3],d['eye'],atol=1e-5)
        assert d['eye']==ref.setdefault('eye',d['eye'])
        assert abs(d['lens_mm']-18/np.tan(np.radians(d['gaze'][2]/2)))<.0001
    elif key=='cycle':
        _,anchor,params=shot(f)
        assert d['anchor']==anchor and d['field']==json.loads(json.dumps(params))
        assert d['projection']==('PERSP' if anchor=='seat'else 'ORTHO')
        assert d['floor']==(0 if anchor=='ground'else None)
        m=np.asarray(d['world_camera'] if anchor=='ground' else d['transform'])
        axis=m[:3,2]
        if anchor=='seat':
            assert np.allclose(m[:3,3],d['eye'],atol=1.e-5)
            yaw,pitch,fov=np.radians(params)
            direction=[np.cos(yaw)*np.cos(pitch),np.sin(yaw)*np.cos(pitch),np.sin(pitch)]
            assert np.max(np.abs(axis+direction))<1.e-5
        else:
            vec,target,span=params
            unit=np.asarray(vec)/np.linalg.norm(vec)
            assert np.max(np.abs(axis-unit))<1.e-5
            assert np.max(np.abs(m[:3,3]-unit*35-target))<2.e-5
            assert abs(d['span']-span)<1.e-5
        if anchor=='ground':assert abs(d['travel']+.347594*d['angle'])<.0001
        else:assert d['travel'] is None
    else:
        ground=camera(f) in {'cross','rollR','rollL'}
        assert d['projection']=='ORTHO'
        assert d['anchor']==('floor'if ground else 'body')
        assert d['floor']==(0 if ground else None)
        assert d['span']==d['field'][2] or abs(d['span']-d['field'][2])<1.e-5
        xf=np.asarray(d['world_camera' if ground else 'transform'])
        assert np.max(np.abs(xf-ref.setdefault(camera(f),xf)))<1.e-5
    return d
def sheet():
    changes=[]
    previous=None
    for n,f in enumerate(frames,1):
        d=check(n)
        captures[f]=dict(sha256=d['image'],meta=sha(path(n).with_suffix('.json')),camera=camera(f),
            transform=d['transform'],**({k:d[k]for k in ('gaze','eye','lens_mm')}if key=='scan'else
                                      {k:d[k]for k in ('world_camera','anchor','root_z','floor','angle','span')}))
        if key=='cycle':
            captures[f].update(field=d['field'],eye=d['eye'],travel=d['travel'])
        j=(n-1)%56
        if not j:
            board=Image.new('RGB',(7*194,8*126),(10,20,28))
            ink=ImageDraw.Draw(board)
            start=f
        x,y=(j%7)*194,(j//7)*126
        with Image.open(path(n))as pic:
            assert pic.mode=='RGB' and pic.size==(w,h)
            board.paste(pic.resize((192,108),Image.Resampling.LANCZOS),(x,y))
            grey=np.asarray(pic.convert('L').resize((384,216),Image.Resampling.BOX),np.int16)
            if n>1 and camera(frames[n-2])==camera(f) and frames[n-2]+1==f:
                diff=np.abs(grey-previous)
                changes.append([f,round(float(diff.mean()),4),int(diff.max()),int(np.count_nonzero(diff>10))])
            previous=grey
        ink.text((x+3,y+108),str(f)+'  '+camera(f),fill=(236,227,197))
        if j==55 or n==count:board.save(out/f'{start:04d}-{f:04d}.jpg',quality=94,subsampling=0)
    save(out/'motion.json',dict(source=digest,scene_frames=frames,
        columns=['scene','mean luma delta','max','pixels >10'],changes=changes))
    print(key,count,'checked, largest luma changes',sorted(changes,key=lambda r:r[1],reverse=True)[:5],flush=True)
def encode(name):
    stage=temp/('work-'+name+'.mp4')
    # Pipe each stored PNG, with no frame interpolation, directory
    # globbing or implicit fill across the omitted cruise section.
    order=range(1,count+1)if name=='forward'else range(count,0,-1)
    vf='scale=iw:ih:flags=bicubic+accurate_rnd:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    args=['ffmpeg','-nostdin','-loglevel','error','-hide_banner','-y','-filter_threads','2',
          '-threads','2','-f','image2pipe','-framerate',str(RATE),'-vcodec','png','-i','pipe:0','-vf',vf,'-an',
          '-vcodec','libx264','-threads','3','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709',
          '-preset','medium','-crf','12','-g','12','-keyint_min','1','-pix_fmt','yuv420p',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
          '-movflags','+faststart','-map_metadata','-1','-frames:v',str(count),str(stage)]
    with subprocess.Popen(args,stdin=subprocess.PIPE)as proc:
        for n in order:
            raw=path(n).read_bytes()
            assert hashlib.sha256(raw).hexdigest()==captures[frames[n-1]]['sha256']
            proc.stdin.write(raw)
        proc.stdin.close()
        assert proc.wait()==0
    ffprobe(stage,w,h,count)
    movie=dest/(name+'.mp4')
    stage.replace(movie)
    return ffprobe(movie,w,h,count)
sheet()
if opt.sheets:sys.exit(0)
dest.mkdir(exist_ok=True)
hold=dest/'stills'
hold.mkdir(exist_ok=True)
pictures={}
for f in anchors:
    if f not in frames:continue
    n=frames.index(f)+1
    p=hold/f'{f:04d}.webp'
    with Image.open(path(n))as pic:
        pic.save(p,method=4,lossless=True)
        with Image.open(p)as copy:assert pic.tobytes()==copy.convert('RGB').tobytes()
    pictures[f]=sha(p)
table=dest/'film-frames.json'
save(table,dict(source=digest,records=captures))
files={d:encode(d)for d in ('forward','reverse')}
spec=dict(source=digest,study=rev,rate=RATE,cell=[w,h],layout=[key],frames=count,scene_frames=frames,
          samples=samples,registration=sha(table),scripts=record,encoder=sha(__file__),
          stills=pictures,files=files,preview=bool(opt.test))
if key=='nose':
    spec.update(sections=SECTIONS,studio=sha(HERE.parent/'visual/r20/review/studio.py'))
elif key=='cycle':spec.update(sections=CUTS)
else:spec.update(stops=gaze.STOPS)
save(dest/'film.json',spec)
tests=dict(verify=sha(HERE/'combined/decode.py'),source=digest,encode=sha(dest/'film.json'),results={},
    note='Half-width, half-height RGB. Error frame indices are 1-based positions in scene_frames in the forward order. These comparisons check delivery, not artistic quality.')
for name in files:
    video=dest/(name+'.mp4')
    assert sha(video)==files[name]['sha256']
    tests['results'][name]=decode(video,1,count,RATE,[key],1,(w,h),lambda t,n:path(n),
        {key:[captures[f]['sha256']for f in frames]})
save(dest/'decode.json',tests)
