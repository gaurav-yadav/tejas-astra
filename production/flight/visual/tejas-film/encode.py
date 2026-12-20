"""Make a chaptered H.264/AAC print and check both streams by decoding.
The first shot of each chapter is an I-frame. Uses FFmpeg and FFprobe.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import os
from tempfile import TemporaryDirectory
import numpy as np
from cut import SHOTS,N,WIDTH,HEIGHT,FPS,AIRCRAFT,EXTENDED,EXTRA,source_frame
from audio import BASE,HZ,decode
from mix import loudness

CHAPTERS=[
    ('insert','First light in the cockpit'),
    ('canopy','Canopy and taxi'),
    ('jetpipe','Takeoff'),
    ('fold','Gear retraction'),
    ('pass','Flyby and bank'),
    ('extend','Gear down and approach'),
    ('settle','Touchdown'),
    ('brakes','Airbrakes and rollout'),
    ('home','Home')]
MOVIE='Tejas-Mk1-First-Light.mp4'
LONG_MOVIE='Tejas-Mk1-First-Light-Extended.mp4'
LONG_CHAPTERS=CHAPTERS[:5]+[('glint','In formation')]+CHAPTERS[5:]

def chapter_times(end):
    sequence,markers=(EXTENDED,LONG_CHAPTERS) if end==N+EXTRA else (SHOTS,CHAPTERS)
    names={s.name:s.start for s in sequence}
    return [(names[key],title) for key,title in markers if names[key]<end]

def chapters(end):
    marks=chapter_times(end)
    label=' | Extended' if end==N+EXTRA else ''
    text=f';FFMETADATA1\ntitle=Tejas Mk1 | First Light{label}\nartist=Tejas Astra\n'
    text+='comment=Original Blender animation and score. Synthetic displays and composite sound.\n'
    for (start,title),stop in zip(marks,[f for f,_ in marks[1:]]+[end]):
        text+=f'[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={start}\nEND={stop}\ntitle={title}\n'
    f=BASE/f'chapters-{end}.ffmeta'
    f.write_text(text)
    return f

def make(end=N,crf=14.5,rate=None):
    if end==N+EXTRA:
        # Link full-resolution PNGs for a single encode. The original movie
        # and its frame numbers remain available separately for comparison.
        with TemporaryDirectory(prefix='cut-',dir=BASE) as tmp:
            folder=Path(tmp)
            for i in range(end):
                sub,j=source_frame(i)
                os.link(BASE/sub/f'{j:04d}.png',folder/f'{i:04d}.png')
            return encode(folder,BASE/LONG_MOVIE,BASE/'extended.wav',EXTENDED,end,crf,rate)
    if not 0<end<=N:
        raise ValueError('Invalid duration')
    dest=BASE/(MOVIE if end==N else f'preview-{end}.mp4')
    return encode(BASE/'graded',dest,BASE/'master.wav',SHOTS,end,crf,rate)

def encode(src,dest,pcm,sequence,end,crf,rate):
    for idx in range(end):
        assert (src/f'{idx:04d}.png').is_file(),idx
    tmp=dest.with_suffix('.writing.mp4')
    meta=chapters(end)
    keyframes=','.join(f'{s.start/FPS:.6f}' for s in sequence if s.start<end)
    command=['ffmpeg','-nostdin','-hide_banner','-v','warning','-y','-threads','3',
             '-framerate',str(FPS),'-start_number','0','-i',str(src/'%04d.png'),
             '-i',str(pcm),'-f','ffmetadata','-i',str(meta),'-t',f'{end/FPS:.8f}',
             '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2',
             '-vf','scale=iw:ih:flags=accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
             '-c:v','libx264','-threads','5','-preset','slow','-profile:v','high','-level:v','4.1',
             '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
             '-x264-params','aq-mode=3:aq-strength=0.85:deblock=-1,-1:colorprim=bt709:transfer=bt709:colormatrix=bt709','-g','48','-keyint_min','1',
             '-force_key_frames',keyframes,'-maxrate','33000k','-bufsize','48000k']
    sound=['-c:a','aac','-b:a','256k','-ar',str(HZ),'-ac','2']
    if end<N:
        sound+=['-af',f'afade=t=out:st={end/FPS-.23:.5f}:d=0.23']
    if rate is None:
        command+=['-crf',str(crf)]
    else:
        command+=['-b:v',f'{rate}k','-passlogfile',str(BASE/'h264-rate')]
        subprocess.run(command+['-pass','1','-an','-f','null','-'],check=True)
        command+=['-pass','2']
    subprocess.run(command+sound+['-movflags','+faststart+write_colr',str(tmp)],check=True)
    verify(tmp,end)
    tmp.replace(dest)
    return dest

def inspect(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams',
                                               '-show_chapters','-show_format','-of','json',str(path)]))

def verify(path,end=N):
    info=inspect(path)
    v,=[s for s in info['streams'] if s['codec_type']=='video']
    a,=[s for s in info['streams'] if s['codec_type']=='audio']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'])==('h264',WIDTH,HEIGHT,'yuv420p')
    assert (v['color_space'],v['color_primaries'],v['color_transfer'])==('bt709',)*3
    assert v['r_frame_rate']==v['avg_frame_rate']==f'{FPS}/1'
    assert int(v['nb_read_frames'])==int(v['nb_frames'])==end
    assert a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==HZ
    for track in [a,v,info['format']]:
        assert abs(float(track['start_time']))<.0001 and abs(float(track['duration'])-end/FPS)<.002
    assert len(info['chapters'])==len(chapter_times(end))
    for ch,(frame,name) in zip(info['chapters'],chapter_times(end)):
        assert abs(float(ch['start_time'])-frame/FPS)<.001 and ch['tags']['title']==name
    data=path.read_bytes()
    assert 0<data.find(b'moov')<data.find(b'mdat')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),
                    '-map','0:v','-map','0:a','-f','null','-'],check=True)
    stereo=decode(path)
    count=end*HZ//FPS
    assert len(stereo)>=count and len(stereo)-count<1024
    stereo=stereo[:count]
    assert np.isfinite(stereo).all()
    lufs,span,peak=loudness(stereo)
    if end in (N,N+EXTRA):
        assert peak<=-1. and -17.2<=lufs<=-15.2
    stats=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),
               model_sha256=AIRCRAFT,frames=end,seconds=end/FPS,width=WIDTH,height=HEIGHT,
               fps=FPS,video=v['codec_name'],audio=a['codec_name'],sample_rate=HZ,channels=2,
               integrated_lufs=lufs,range_lu=span,true_peak_dbtp=peak,
               chapters=[dict(seconds=i/FPS,title=title) for i,title in chapter_times(end)])
    print(json.dumps(stats,indent=2))
    return stats

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    length=parser.add_mutually_exclusive_group()
    length.add_argument('--frames',type=int,default=N)
    length.add_argument('--extended',action='store_true')
    parser.add_argument('--crf',type=float,default=14.5)
    parser.add_argument('--kbps',type=int,help='Use two-pass bitrate control instead')
    parser.add_argument('--verify',type=Path)
    opts=parser.parse_args()
    if opts.extended:opts.frames=N+EXTRA
    if opts.verify:
        verify(opts.verify,opts.frames)
    else:
        print(make(opts.frames,opts.crf,opts.kbps))
