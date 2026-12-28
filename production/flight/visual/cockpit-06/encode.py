"""Assemble real camera samples from the saved study without interpolation."""
from pathlib import Path
from hashlib import sha256
import subprocess
import json
import sys
import re
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parents[4]
dest=root/'production/evidence/cockpit-06'
scratch=root/'.research/phase6/motion'
hashfile=lambda p:sha256(p.read_bytes()).hexdigest()

def encode(name,shots):
    assert re.fullmatch('[a-z]+',name)
    study=json.loads((dest/'variant.json').read_text())['study']
    args=['ffmpeg','-loglevel','error','-nostdin','-y']
    chain=''
    info={}
    for i,shot in enumerate(shots):
        assert shot in ('pad','faceplate','web','trim','type') and shot not in info
        frames=[]
        diffs=[]
        for j in range(96):
            job=f'{shot}{j:03}.sun'
            record=json.loads((scratch/(job+'.json')).read_text())
            image=scratch/(job+'.png')
            assert record['study']==study and record['job']==job and record['revision']=='reopen'
            assert record['samples']==24 and record['size'][0]==1080
            assert record['sha256']==hashfile(image)
            frames.append(record['sha256'])
            with Image.open(image) as im:
                assert list(im.size)==record['size']
                a=np.array(im.resize((270,240),Image.Resampling.LANCZOS),dtype=np.int16)
                assert a.std()>5
            if j:diffs.append(float(np.abs(a-last).mean()))
            last=a
        assert len(set(frames))==96
        info[shot]=dict(sequence=sha256(''.join(frames).encode()).hexdigest(),
                        meanFrameDelta=round(float(np.mean(diffs)),4),
                        maxFrameDelta=round(max(diffs),4))
        args+=['-framerate','24','-i',str(scratch/(shot+'%03d.sun.png'))]
        chain+=f'[{i}:v]trim=end_frame=96,pad=1080:1080:(ow-iw)/2:(oh-ih)/2:black,setsar=1[s{i}];'
    chain+=''.join(f'[s{i}]' for i in range(len(shots)))+f'concat=n={len(shots)}:v=1:a=0,format=yuv420p[out]'
    movie=dest/(name+'.mp4')
    args+=['-filter_complex',chain,'-map','[out]','-an','-c:v','libx264','-preset','slow',
           '-crf','16','-movflags','+faststart',str(movie)]
    subprocess.run(args,check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames',
        '-show_streams','-of','json',str(movie)]))['streams']
    assert len(probe)==1
    s=probe[0]
    assert (s['width'],s['height'],s['codec_name'],s['r_frame_rate'])==(1080,1080,'h264','24/1')
    assert int(s['nb_read_frames'])==len(shots)*96
    report=dict(study=study,movie=hashfile(movie),shots=info,seconds=len(shots)*4,frames=len(shots)*96)
    (dest/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(name,report)

if __name__=='__main__':
    assert len(sys.argv)>2
    encode(sys.argv[1],sys.argv[2:])
