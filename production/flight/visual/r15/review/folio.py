"""Publish version-matched studio frames and the change cadence of the small faces.
The pilot's eye crop is rendered in Blender at each keyed step. Hold each crop
until the next input in a 24 fps movie. Room and lighting are fixed.
"""
from pathlib import Path
import hashlib,json,sys,subprocess
from PIL import Image

root=Path.cwd()
folder=root/'production/evidence'
out=folder/'mac-visual-r15'
shots=root/'.research'
assets=out/'views'
assets.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
study={}
for rev in [14,15]:
    local=folder/f'mac-visual-r{rev}'
    s=read(local/'study.json')
    assert sha(local/s['file'])==s['sha256']
    study[rev]=s['sha256']
assert study[14]==read(out/'study.json')['direct_parent_sha256']
base=root/'production/flight/motion/capture.py'
other=root/'production/flight/visual/r13/review/photograph.py'
records={}
def frame(tag,k,f,rev=15):
    img=shots/f'mac-visual-r{rev}'/'shots'/tag/f'{k}-{f:04d}.png'
    data=read(img.with_suffix('.json'))
    assert data['image']==sha(img) and study[rev]==data['source'] and data['frame']==f
    if tag=='band':
        assert data['author']==sha(Path(__file__).with_name('band.py'))
        assert data['size']==[1152,288]
    else:
        assert data['capture'] in (sha(base),sha(other))
        assert data['lens']==k.removesuffix('Low')
        assert data.get('level',1)==(.205 if k.endswith('Low') else 1)
    with Image.open(img) as im:assert list(im.size)==data['size']
    return img,data

def band():
    keys=[j['f']for j in read(out/'inputs.json')['keys']if 349<=j['f']<=445]
    assert keys==list(range(349,446,3))
    seq=[frame('band','band',f)for f in keys]
    dest=assets/'upper.mp4'
    if 'movie' in sys.argv or not dest.exists():
        proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','24',
            '-vcodec','png','-threads','2','-i','pipe:0','-an','-c:v','libx264','-crf','12',
            '-movflags','+faststart','-pix_fmt','yuv420p','-g','9','-threads','3',str(dest)],stdin=subprocess.PIPE)
        for (pic,d),end in zip(seq,keys[1:]+[446]):
            for _ in range(end-d['frame']):proc.stdin.write(pic.read_bytes())
        proc.stdin.close()
        assert proc.wait()==0
    decoded=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=nb_read_frames,r_frame_rate,width,height','-count_frames',
        '-of','json',str(dest)]))['streams'][0]
    assert decoded==dict(width=1152,height=288,r_frame_rate='24/1',nb_read_frames='97')
    print('UPPER',len(keys),decoded)
    return dict(path='views/upper.mp4',sha256=sha(dest),frames=keys,decode=decoded,
                first=seq[0][1],pictures=[d['image']for _,d in seq])
def still(tag,k,f,rev=15):
    img,data=frame(tag,k,f,rev)
    dest=assets/f'{rev}-{k}-{f}.webp'
    with Image.open(img) as im:im.save(dest,quality=98,method=4)
    url='views/'+dest.name
    records[url]=dict(record=data,sha256=sha(dest))
    return url

def pack():
    film=band()
    shots={}
    for tag,lenses in [
        ('eyeb',dict(panel=[1,289,373,421,517],forward=[1,373,517],panelLow=[373],
                     forwardLow=[373],close=[373],high=[373],leftEye=[373],rightEye=[373])),
        ('full',{'panel':[73,349,397,445,589],'forward':[73,589],'level-eye':[373],'wide':[373],
            'console-L':[373],'console-R':[373],'turn-L':[73,373],'turn-R':[73,373],'left':[373],'right':[373]})]:
        for k,frames in lenses.items():
            for f in frames:shots.setdefault(k,{})[f]=still(tag,k,f)
    compare={}
    for k in ('panel','panelLow','forward','close'):
        old=still('last',k,373,14)
        a,b=records[old]['record'],records[shots[k][373]]['record']
        assert all(a[p]==b[p]for p in ['size','samples','lens','frame','transform','projection','capture'])
        assert a.get('level',1)==b.get('level',1)
        compare[k]=old
    for f in (349,373,397,421,445):assert f in shots['panel']
    origins={}
    for file in ('Frontlines-03m26s.png','LIMA-03m07s5.jpg'):
        photo=root/'References/Cockpit-19'/file
        with Image.open(photo)as pic:origins[file]=dict(sha256=sha(photo),size=pic.size)
    (out/'captures.json').write_text(json.dumps(dict(studies=study,stills=records,movie=film,
               references=origins,pack=sha(__file__)),indent=1)+'\n')
    (out/'views.js').write_text('const BOOK='+json.dumps(dict(shots=shots,old=compare,samples=film['frames'],
                 movie=film['path']),indent=1)+';\n')
    print('STILLS',len(records),'LENSES',len(shots),'PAIRS',len(compare))

if __name__=='__main__':
    if 'movie' in sys.argv:band()
    else:pack()
