"""Synchronize the two unmodified opening sequences at source frame boundaries."""
import hashlib,json,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
tags=['mac-visual-r18','mac-visual-r19']
src=[Path('.research')/tag/'shots/turn'for tag in tags]
evidence=[Path('production/evidence')/tag for tag in tags]
films=[json.loads((p/'film.json').read_text())for p in evidence]
movies=[p/'views/canopy.mp4' for p in evidence]
assert all(sha(p)==f['sha256'] for p,f in zip(movies,films))
ignored={'source','arc'}
a,b=[{k:v for k,v in item['shot'].items()if k not in ignored} for item in films]
assert a==b
for n in range(25,146):
    a,b=[item['raw'][str(n)]for item in films]
    assert a['angle']==b['angle']
    assert all(sha(p/f'turnUp-{n:04d}.png')==v['png'] for p,v in zip(src,(a,b)))
out=evidence[1]/'views/together.mp4'
cmd=['ffmpeg','-nostdin','-loglevel','error','-y']
for p in src:cmd+=['-framerate','24','-start_number','25','-threads','2','-i',str(p/'turnUp-%04d.png')]
cmd+=['-filter_complex_threads','2','-filter_complex','[0:v][1:v]hstack=inputs=2,format=yuv420p[out]','-map','[out]',
      '-frames:v','121','-threads','3','-c:v','libx264','-preset','medium','-crf','13','-g','8','-movflags','+faststart',str(out)]
subprocess.run(cmd,check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-of','json','-select_streams','v:0',
    '-show_entries','stream=codec_name,pix_fmt,width,height,nb_frames,avg_frame_rate,duration',str(out)]))['streams'][0]
assert probe['width']==1920 and probe['height']==540 and int(probe['nb_frames'])==121 and probe['avg_frame_rate']=='24/1'
check={}
decode=subprocess.Popen(['ffmpeg','-nostdin','-loglevel','error','-threads','2','-i',str(out),'-threads','1',
        '-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
for f in range(25,146):
    frame=np.frombuffer(decode.stdout.read(1920*540*3),dtype=np.uint8).reshape((540,1920,3))
    sides=[]
    for j,p in enumerate(src):
        picture=np.asarray(Image.open(p/f'turnUp-{f:04d}.png').convert('RGB')).astype(np.int16)
        error=float(np.abs(frame[:,j*960:(j+1)*960]-picture).mean())
        assert error<4
        sides.append(round(error,3))
    check[str(f)]=sides
assert not decode.stdout.read() and decode.wait()==0
record=dict(left=films[0]['shot']['source'],right=films[1]['shot']['source'],checked=probe,sha256=sha(out),
    movies=[sha(p)for p in movies],mean_abs_decode=check,process=sha(__file__),range=[25,145],shared_angles=True)
(evidence[1]/'comparison.json').write_text(json.dumps(record,indent=1)+'\n')
print('Paired',probe,'max channel error by frame',max(max(v)for v in check.values()))
