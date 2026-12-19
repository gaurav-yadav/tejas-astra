"""Two short matched left/right films, 19 and 20 side-by-side.
Read each decoded half back against the source frame. No motion synthesis.
"""
import hashlib,json,subprocess
from pathlib import Path
from PIL import Image
import numpy as np
ev=Path('production/evidence')
v=ev/'mac-visual-r20'
sha=lambda file:hashlib.sha256(Path(file).read_bytes()).hexdigest()
load=lambda file:json.loads(file.read_text())
sources={k:sha(ev/('mac-visual-r'+k)/('Tejas-Mk1-visual-r'+k+'.blend')) for k in ['19','20']}
ledger=dict(sources=sources,test=sha(__file__),studio=sha(Path(__file__).with_name('studio.py')),movies={})
for key,start,lens in [('rollOut',189,'taxiL'),('settle',573,'taxiR')]:
    roots=[Path('.research')/('mac-visual-r'+k)/'shots'/('taxi'+k)for k in ['19','20']]
    selected={}
    for f in range(start,start+33):
        sides={}
        for k,base in zip(['19','20'],roots):
            raw=base/(lens+f'-{f:04d}.png')
            meta=load(raw.with_suffix('.json'))
            assert meta['source']==sources[k] and meta['image']==sha(raw) and meta['wrapper']==ledger['studio']
            assert meta['anchor']=='floor'and meta['floor']==0 and meta['size']==[960,540] and meta['frame']==f
            sides[k]=meta
        a,b=sides.values()
        for field in ['angle','world_camera','samples','span','light','tanks','frame']:assert a[field]==b[field]
        selected[f]=dict(angle=a['angle'],z=[a['root_z'],b['root_z']],original=[a['image'],b['image']])
    path=v/'views'/(key+'.mp4')
    cmd=['ffmpeg','-nostdin','-loglevel','error','-y']
    for folder in roots:cmd+=['-framerate','24','-start_number',str(start),'-threads','2','-i',str(folder/(lens+'-%04d.png'))]
    subprocess.run(cmd+['-filter_complex_threads','2','-filter_complex','[0:v][1:v]hstack=inputs=2,format=yuv420p[out]',
        '-map','[out]','-frames:v','33','-threads','3','-c:v','libx264','-preset','medium','-crf','13','-g','6','-movflags','+faststart',str(path)],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-of','json','-select_streams','v:0',
        '-show_entries','stream=codec_name,pix_fmt,width,height,nb_frames,avg_frame_rate,duration',str(path)]))['streams'][0]
    assert probe['avg_frame_rate']=='24/1' and int(probe['nb_frames'])==33
    reader=subprocess.Popen(['ffmpeg','-loglevel','error','-threads','2','-i',str(path),'-threads','1','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
    for f,q in selected.items():
        frame=np.frombuffer(reader.stdout.read(540*1920*3),dtype=np.uint8).reshape(540,1920,3)
        q['decode']=[]
        for j,base in enumerate(roots):
            with Image.open(base/(lens+f'-{f:04d}.png'))as im:p=np.asarray(im.convert('RGB')).astype(np.int16)
            e=float(abs(p-frame[:,j*960:(j+1)*960]).mean())
            assert e<4
            q['decode'].append(round(e,3))
    assert not reader.stdout.read()and reader.wait()==0
    print(key,probe['nb_frames'],sha(path),max(max(q['decode'])for q in selected.values()))
    ledger['movies'][key]=dict(sha256=sha(path),stream=probe,world_camera=a['world_camera'],span=a['span'],lens=lens,checks=selected)
(v/'film.json').write_text(json.dumps(ledger,indent=1)+'\n')
