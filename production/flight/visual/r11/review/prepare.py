"""Verify the frame source and pack the original Blender renders for local review."""
from pathlib import Path
import json, hashlib, subprocess, sys
from PIL import Image

root=Path.cwd()
ev=root/'production/evidence/mac-visual-r11'
source=root/'.research/mac-visual-r11/shots'
folder=ev/'motion'
folder.mkdir(exist_ok=True)
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ref=json.loads((ev/'study.json').read_text())
assert digest(ev/ref['file']) == ref['sha256']
angles=['axis','lateL','plateR']
stills=['broadL','broadR','tailL','tailR','approachRPair','plateLRake','plateRRake']


def check(path):
    j=json.loads(path.with_suffix('.json').read_text())
    assert j['source']==ref['sha256'] and digest(path)==j['image']
    assert j['capture']==digest(root/'production/flight/motion/capture.py')
    return j


def film(angle):
    assert angle in angles
    frames=[check(source/'film'/f'{angle}-{i:04d}.png') for i in range(565,674)]
    assert [v['frame'] for v in frames]==list(range(565,674))
    assert all(v['lens']==angle and v['samples']==5 and v['size']==[1152,648] for v in frames)
    first=frames[0]
    target=folder/(angle+'.mp4')
    if not target.exists():
        subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-n','-threads','2',
            '-framerate','24','-start_number','565','-i',str(source/'film'/(angle+'-%04d.png')),
            '-frames:v','109','-an','-c:v','libx264','-threads','3','-pix_fmt','yuv420p',
            '-preset','slow','-g','12','-crf','15','-movflags','+faststart',str(target)],check=True)
    cmd=['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries',
          'stream=nb_read_frames,width,height,r_frame_rate','-of','json',str(target)]
    stats=json.loads(subprocess.check_output(cmd))['streams'][0]
    assert stats=={'nb_read_frames':'109','width':1152,'height':648,'r_frame_rate':'24/1'}
    return dict(sha256=digest(target),first=first,decoded=stats,frames=[x['image'] for x in frames])


def photos():
    out={}
    for k in stills:
        for i in ([577,589,601] if k.startswith(('broad','tail')) else [577,601]):
            p=source/'stills'/f'{k}-{i:04d}.png'
            j=check(p)
            assert j['frame']==i and j['samples']==10
            dest=folder/(k+'-'+str(i)+'.webp')
            with Image.open(p) as image:
                image.save(dest,quality=96,method=5)
            out[dest.name]=dict(sha256=digest(dest),**j)
    return out


if __name__=='__main__':
    if len(sys.argv)>1:
        for job in sys.argv[1:]:
            if job=='photos':photos()
            else:film(job)
    else:
        data=dict(source=ref['sha256'],images=photos(),clips={k:film(k) for k in angles})
        with (ev/'captures.json').open('x') as fp:json.dump(data,fp,indent=1);fp.write('\n')
