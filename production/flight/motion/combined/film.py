"""Pack four verified views into one video image for exact synchronization.
Project root, project Python, ffmpeg and ffprobe. Use --test N to exercise a
short prefix in project scratch. Run without --test for both full-length cuts.
"""
from record import (OUT,TEMP,CAMS,CUTS,FRAMES,RATE,W,H,location,sha,index,save,Path,read,DIGEST)
import argparse,subprocess,os,json
def ffprobe(path,width,height,count):
    cmd=['ffprobe','-v','error','-select_streams','v:0','-show_entries',
         'stream=codec_name,nb_frames,width,height,r_frame_rate,avg_frame_rate,duration,sample_aspect_ratio,pix_fmt,color_range,color_space,color_transfer,color_primaries,start_time',
         '-of','json',str(path)]
    spec,=json.loads(subprocess.check_output(cmd))['streams']
    assert (spec['width'],spec['height'])==(width,height)and int(spec['nb_frames'])==count,spec
    assert spec['r_frame_rate']==spec['avg_frame_rate']==f'{RATE}/1'
    assert spec['pix_fmt']=='yuv420p' and spec['codec_name']=='h264'
    assert spec['color_space']==spec['color_transfer']==spec['color_primaries']=='bt709'
    assert abs(float(spec['duration'])-count/RATE)<.00001 and float(spec['start_time'])==0.,spec
    assert path.stat().st_size<97000000
    return dict(file=path.name,bytes=path.stat().st_size,sha256=sha(path),stream=spec)
def links(track,reverse,count):
    folder=TEMP/f'input-{count}'/('back'if reverse else 'ahead')/track
    folder.mkdir(exist_ok=True,parents=True)
    for j in range(1,count+1):
        f=count+1-j if reverse else j
        origin=location(track,f)
        file=folder/f'{j:04d}.png'
        if file.is_symlink():
            assert file.resolve()==origin
        else:
            assert not file.exists()
            file.symlink_to(os.path.relpath(origin,folder))
    return folder/'%04d.png'
def render(path,reverse,count):
    args=['ffmpeg','-nostdin','-loglevel','error','-hide_banner','-y','-filter_complex_threads','2']
    steps=[]
    for j,track in enumerate(CAMS):
        src=links(track,reverse,count)
        args+=['-framerate',str(RATE),'-threads','1','-start_number','1','-i',str(src)]
        # Matrix and range are explicit on RGB to video conversion.
        steps.append(f'[{j}:v]scale=iw:ih:flags=bicubic+accurate_rnd:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1[t{j}]')
    steps.append(f'[t0][t1][t2][t3]xstack=inputs=4:layout=0_0|{W}_0|0_{H}|{W}_{H}:shortest=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[out]')
    args+=['-filter_complex',';'.join(steps),'-map','[out]','-an','-vcodec','libx264','-threads','3',
           '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-preset','medium','-crf','13','-g','12','-keyint_min','1','-pix_fmt','yuv420p',
           '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
           '-movflags','+faststart','-map_metadata','-1','-frames:v',str(count)]
    stage=TEMP/('work-'+path.name)
    subprocess.run(args+[str(stage)],check=True)
    ffprobe(stage,W*2,H*2,count)
    stage.replace(path)
    return ffprobe(path,W*2,H*2,count)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--test',type=int,default=0)
    opts=p.parse_args()
    count=opts.test or FRAMES
    assert 1<=count<=FRAMES
    folder=TEMP/('test-'+str(count))if opts.test else OUT
    folder.mkdir(exist_ok=True)
    info=index(count)
    frames=folder/'film-frames.json'
    save(frames,info)
    manifest=dict(source=DIGEST,frames=count,rate=RATE,layout=CAMS,cell=[W,H],registration=sha(frames),
                  encoder=sha(__file__),cuts=CUTS,files={},preview=bool(opts.test),
                  note='One image per frame, each tile at its original raster size. Independent forward and reverse encodes from the same original sequence. No tweening or retiming.')
    print('Frames, cameras and source hashes verified',count,flush=True)
    for reverse in (False,True):
        direction='reverse'if reverse else 'forward'
        path=folder/(direction+'.mp4')
        file=render(path,reverse,count)
        manifest['files'][direction]=file
        print('Encoded',direction,file['bytes'],flush=True)
    save(folder/'film.json',manifest)
if __name__=='__main__':main()
