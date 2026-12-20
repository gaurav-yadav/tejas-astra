"""Render frames are unaltered RGBA. Place on a mid sky for the two 24 fps films.
Call with sweep or combo after edges.py. Exclude the control view.
"""
from pathlib import Path
import hashlib,sys,json,subprocess
rev='mac-visual-r16'
mode=sys.argv[1]
key={'sweep':'back','combo':'aftRPlus'}[mode]
stage=Path('.research')/rev/'shots'/mode
ev=Path('production/evidence')/rev
here=Path(__file__).resolve().parent
view=ev/'views'
view.mkdir(exist_ok=True)
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
info=json.loads((ev/'study.json').read_text())
assert sha(ev/'Tejas-Mk1-visual-r16.blend')==info['sha256']
details={}
signature=None
for frame in range(349,446):
    shot=stage/f'{key}-{frame:04d}.png'
    m=json.loads(shot.with_suffix('.json').read_text())
    assert sha(shot)==m['image'] and m['source']==info['sha256'] and frame==m['frame']
    assert m['capture']==sha(here/('challenge.py' if mode=='combo'else 'edges.py')) and m['base']==sha('production/flight/motion/capture.py')
    assert m['temporary_brakes']==(mode=='combo')
    assert m['size']==[1056,594] and set(m['angles'].values())=={50 if mode=='combo' else 0}
    invariant={n:x for n,x in m.items()if n not in ['frame','image']}
    if not signature:signature=invariant
    assert signature==invariant
    details[frame]=m['image']
target=view/(mode+'.mp4')
subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-framerate','24','-start_number','349','-threads','2',
  '-i',str(stage/(key+'-%04d.png')),'-f','lavfi','-i','color=c=0x98AEBE:s=1056x594:r=24',
  '-filter_complex_threads','2','-filter_complex','[1:v][0:v]overlay=shortest=1:format=auto,format=yuv420p',
  '-frames:v','97','-threads','3','-c:v','libx264','-preset','medium','-crf','14','-g','12','-movflags','+faststart',str(target)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-of','json','-select_streams','v:0',
    '-show_entries','stream=codec_name,pix_fmt,width,height,nb_frames,avg_frame_rate,duration',str(target)]))['streams'][0]
assert int(probe['nb_frames'])==97 and probe['avg_frame_rate']=='24/1' and probe['pix_fmt']=='yuv420p'
(ev/(mode+'.json')).write_text(json.dumps(dict(shot=signature,raw=details,output=target.name,
    movie=sha(target),backdrop='#98aebe',checked=probe,process=sha(__file__)),indent=1)+'\n')
print(mode,probe)
