"""Encode the reviewed Blender camera frames in timeline order using local FFmpeg.
No image interpolation. Unless explicitly asked for a reduced cadence proof,
every frame must be present. The original camera animation remains in the asset.
"""
from pathlib import Path
import hashlib,json,subprocess,sys,os
base=Path.cwd()
source=base/'Tejas-Mk1.blend'
rev='P5-r02'
folder=base/'production/evidence'/rev
scratch=base/'.research/consolidate-17'
images=scratch/'film'/rev
destination=folder/'Tejas-Mk1.mp4'
args=sys.argv[1:]
test='--test'in args
reduced='--sampled'in args
if test:destination=scratch/'preview.mp4'
target=scratch/('pending-'+destination.name)
assert not target.exists() and not destination.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
key=json.loads((folder/'study.json').read_text())['sha256']
assert sha(source)==key
def path(f):return images/('camera_%03d.png'%f)
# Hold the preceding real frame if the viewer has only alternate frames in
# a shot. Never bridge a camera cut or synthesize motion between stills.
clips=[1,25,89,138,193,241,338,398,446,469,566,602]
if test:sequence=[(i,i)for i in range(1,201,2)]
else:
    sequence=[]
    for a,b in zip(clips,clips[1:]):
        complete=all(path(f).is_file()for f in range(a,b))
        if not complete and not reduced:raise SystemExit('Missing camera frame in shot '+str(a))
        for f in range(a,b):
            j=f if complete or f%2 else (f+1 if f==a else f-1)
            assert path(j).is_file() and a<=j<b,j
            sequence.append((f,j))
ffmpeg=['ffmpeg','-nostdin','-n','-loglevel','error','-f','image2pipe','-framerate','24','-vcodec','png','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-g','48','-force_key_frames',','.join('%.6f'%((a-1)/24)for a in clips[1:-1] if a<len(sequence)),'-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart','-metadata','title=Tejas Mk1  |  LA-5097  |  Exterior','-metadata','comment=Original visual study, P5-r02. Provisional motion.','-f','mp4',str(target)]
proc=subprocess.Popen(ffmpeg,stdin=subprocess.PIPE)
for f,j in sequence:
    data=path(j).read_bytes()
    assert data.startswith(b'\x89PNG') and data[-8:-4]==b'IEND'
    proc.stdin.write(data)
proc.stdin.close()
assert proc.wait()==0
check=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=width,height,codec_name,pix_fmt,r_frame_rate,nb_read_frames,duration','-of','json',str(target)])
info=json.loads(check)['streams'][0]
assert int(info['nb_read_frames'])==len(sequence) and info['r_frame_rate']=='24/1'
assert info['width']==1152 and info['height']==648
subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(target),'-f','null','-'],check=True)
os.rename(target,destination)
result=dict(revision=rev,source_sha256=key,film_sha256=sha(destination),film=destination.name,stream=info,bytes=destination.stat().st_size,distinct_source_frames=len(set(j for f,j in sequence)),held_frames=[f for f,j in sequence if f!=j],camera_cuts=clips[:-1])
print(json.dumps(result,indent=1))
if not test:(folder/'film.json').write_text(json.dumps(result,indent=2)+'\n')

