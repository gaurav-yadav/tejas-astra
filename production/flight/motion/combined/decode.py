"""Decode each output frame and compare each view to the actual Blender
source for that frame and direction. The tolerance is for finding bad
cuts, large transfer errors and swapped tiles. It cannot prove fidelity
or discriminate between almost identical adjacent frames by itself.
Use --test 56 for a scratch-only check of the matching film.py prefix.
"""
from pathlib import Path
import argparse,json,subprocess,hashlib
import numpy as np
from PIL import Image
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def decode(path,first,count,rate,layout,cols,full,source,hashes):
    w,h=full[0]//2,full[1]//2
    assert len(layout)%cols==0
    width,height=cols*w,len(layout)//cols*h
    times=json.loads(subprocess.check_output(['ffprobe','-v','error','-threads','2','-select_streams','v:0',
        '-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(path)]))['frames']
    assert len(times)==count
    error=max(abs(float(t['best_effort_timestamp_time'])-i/rate)for i,t in enumerate(times))
    assert error<1e-5
    cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-i',str(path),'-filter_threads','2',
        '-vf',f'scale={width}:{height}:flags=area+accurate_rnd:in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24',
        '-fps_mode','passthrough','-f','rawvideo','pipe:1']
    errors={k:[] for k in layout}
    with subprocess.Popen(cmd,stdout=subprocess.PIPE)as proc:
        try:
            for i in range(count):
                frame=first+(count-1-i if path.stem=='reverse'else i)
                data=proc.stdout.read(width*height*3)
                im=np.frombuffer(data,np.uint8).reshape((height,width,3))
                for n,t in enumerate(layout):
                    y,x=divmod(n,cols)
                    tile=im[y*h:(y+1)*h,x*w:(x+1)*w]
                    raw=source(t,frame)
                    assert sha(raw)==hashes[t][frame-first]
                    with Image.open(raw) as ref:
                        assert list(ref.size)==list(full)
                        original=np.asarray(ref.convert('RGB').resize((w,h),Image.Resampling.BOX),np.int16)
                    delta=np.abs(tile-original)
                    errors[t].append((frame,float(delta.mean()),int(delta.max()),float(np.mean(delta>20))))
            assert not proc.stdout.read(1)
            assert proc.wait()==0
        finally:
            if proc.poll()is None:proc.kill()
    result={}
    for t,rows in errors.items():
        worst=max(rows,key=lambda v:v[1])
        outlier=max(rows,key=lambda v:v[3])
        result[t]=dict(count=len(rows),mean_absolute_rgb=round(float(np.mean([a[1]for a in rows])),4),
            worst_mean=round(worst[1],4),worst_mean_frame=worst[0],
            largest_single_channel_error=max(a[2]for a in rows),
            most_channels_over_20_fraction=round(outlier[3],7),most_over_20_frame=outlier[0])
        assert worst[1]<4 and outlier[3]<.025,(t,result[t])
    print(path.name,count,result,flush=True)
    return dict(sha256=sha(path),frame_count=count,max_timestamp_error_seconds=error,
        raster_per_tile=[w,h],views=result)
def main():
    from record import OUT,TEMP,location,FRAMES,CAMS,read,DIGEST,save,W,H,RATE
    parser=argparse.ArgumentParser()
    parser.add_argument('--test',type=int,default=0)
    opts=parser.parse_args()
    folder=TEMP/f'test-{opts.test}'if opts.test else OUT
    specs=read(folder/'film.json')
    register=folder/'film-frames.json'
    assert specs['registration']==sha(register) and specs['source']==DIGEST
    assert specs['frames']==(opts.test or FRAMES) and specs['layout']==CAMS
    checks=dict(verify=sha(__file__),source=DIGEST,encode=sha(folder/'film.json'),results={},
        note='RGB at half width and half height. Error samples use 8-bit channel values. The direct encode order and the original hashes establish frame provenance. Tolerance checks are not a motion verdict.')
    for direction in ('forward','reverse'):
        movie=folder/f'{direction}.mp4'
        assert sha(movie)==specs['files'][direction]['sha256']
        checks['results'][direction]=decode(movie,1,specs['frames'],RATE,CAMS,2,(W,H),location,read(register)['sequences'])
    save(folder/'decode.json',checks)
if __name__=='__main__':main()
