"""Render-to-encode provenance for the fixed eye on the final selected 18."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
from PIL import Image

sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
rev='mac-visual-r18'
ev=Path('production/evidence')/rev
stage=Path('.research')/rev/'shots/turn'
here=Path(__file__).resolve().parent
ref=json.loads((ev/'canopy-check.json').read_text())
selected=sha(ev/'Tejas-Mk1-visual-r18.blend')
assert selected==ref['sha256']
angles=dict(ref['keyed'])
signature=None
rows={}
for f in range(25,146):
    p=stage/f'turnUp-{f:04d}.png'
    m=json.loads(p.with_suffix('.json').read_text())
    assert m['source']==selected and m['image']==sha(p)
    assert f==m['frame'] and m['open']==angles[f]
    assert m['arc']==sha(here/'arc.py') and m['capture']==sha('production/flight/motion/capture.py')
    assert not m['persistence'] and m['size']==[960,540] and m['angles']==[-33,24,102]
    sig={k:v for k,v in m.items() if k not in ('frame','open','image')}
    if signature is None:signature=sig
    assert signature==sig
    rows[f]=dict(png=m['image'],angle=m['open'])
# The hold is rendered, not copied. Compare source changes and decoded frames.
movie=ev/'views/canopy.mp4'
subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-framerate','24','-start_number','25',
    '-threads','2','-i',str(stage/'turnUp-%04d.png'),'-frames:v','121','-vf','format=yuv420p',
    '-threads','3','-c:v','libx264','-preset','medium','-crf','13','-g','8','-movflags','+faststart',str(movie)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-of','json','-select_streams','v:0',
    '-show_entries','stream=codec_name,pix_fmt,width,height,nb_frames,avg_frame_rate,duration',str(movie)]))['streams'][0]
assert int(probe['nb_frames'])==121 and probe['avg_frame_rate']=='24/1' and probe['pix_fmt']=='yuv420p'
decode=subprocess.Popen(['ffmpeg','-nostdin','-loglevel','error','-threads','2','-i',str(movie),'-threads','1',
        '-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
previous=None
for f,row in rows.items():
    orig=np.asarray(Image.open(stage/f'turnUp-{f:04d}.png').convert('RGB')).astype(np.int16)
    frame=np.frombuffer(decode.stdout.read(960*540*3),dtype=np.uint8).reshape(orig.shape)
    row['mean_abs_decode']=round(float(np.abs(frame-orig).mean()),3)
    assert row['mean_abs_decode']<4
    if previous is not None:row['mean_abs_step']=round(float(np.abs(orig-previous).mean()),5)
    previous=orig
assert not decode.stdout.read() and decode.wait()==0
hold=max(rows[i]['mean_abs_step'] for i in range(74,98))
record=dict(shot=signature,raw=rows,output=movie.name,sha256=sha(movie),checked=probe,process=sha(__file__),
    max_hold_step=hold,description='121 consecutive source frames. Fixed eye. Values are mean channel differences on a 0–255 scale. Review the turn and the bright inserts in motion.')
(ev/'film.json').write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
print(probe,'Hold',hold,'largest steps',sorted((v.get('mean_abs_step',0),f) for f,v in rows.items())[-5:])
