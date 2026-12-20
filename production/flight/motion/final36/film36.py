"""Package the four synchronized views and decode both films.
Use --test N for a short prefix in project scratch, or no arguments for
the full 673-frame programme. Original stills are lossless four-view images.
"""
from pathlib import Path
import sys,argparse,subprocess,json
from PIL import Image
from record import (CAMS,CUTS,DIGEST,FRAMES,RATE,HERE,TEMP,OUT,W,H,
                    read,save,sha,index,location)
sys.path.insert(1,str(HERE.parent))
from combined.film import ffprobe,links
from combined.decode import decode

HOLDS=(1,49,73,157,217,289,337,373,421,501,517,589,601,625,645,673)
def assemble(folder,count):
    dest=folder/'stills'
    dest.mkdir(exist_ok=True)
    files={}
    for f in HOLDS:
        if f>count:continue
        group=Image.new('RGB',(2*W,2*H))
        for i,t in enumerate(CAMS):
            with Image.open(location(t,f))as tile:
                assert tile.size==(W,H) and tile.mode=='RGB'
                group.paste(tile,(i%2*W,i//2*H))
        out=dest/f'{f:04d}.webp'
        if not out.exists():group.save(out,lossless=True,method=4)
        with Image.open(out)as saved:
            assert saved.convert('RGB').tobytes()==group.tobytes()
        files[f]=sha(out)
    return files
def render(folder,reverse,count):
    name='reverse'if reverse else'forward'
    work=TEMP/f'work-{count}-{name}.mp4'
    final=folder/(name+'.mp4')
    args=['ffmpeg','-nostdin','-loglevel','error','-hide_banner','-y','-filter_complex_threads','2']
    parts=[]
    for i,t in enumerate(CAMS):
        args+=['-framerate',str(RATE),'-threads','1','-start_number','1','-i',str(links(t,reverse,count))]
        parts.append(f'[{i}:v]scale=iw:ih:flags=bicubic+accurate_rnd:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1[t{i}]')
    parts.append(f'[t0][t1][t2][t3]xstack=inputs=4:layout=0_0|{W}_0|0_{H}|{W}_{H}:shortest=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[out]')
    args+=['-filter_complex',';'.join(parts),'-map','[out]','-an','-vcodec','libx264','-threads','3',
           '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709',
           '-preset','slow','-crf','15','-maxrate','13000k','-bufsize','20000k',
           '-g','24','-keyint_min','1','-pix_fmt','yuv420p','-colorspace','bt709',
           '-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
           '-movflags','+faststart','-map_metadata','-1','-frames:v',str(count),str(work)]
    subprocess.run(args,check=True)
    ffprobe(work,W*2,H*2,count)
    work.replace(final)
    return ffprobe(final,W*2,H*2,count)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--test',type=int,default=0)
    opts=p.parse_args()
    count=opts.test or FRAMES
    folder=TEMP/f'test-{count}' if opts.test else OUT
    folder.mkdir(exist_ok=True)
    rec=index(count)
    path=folder/'film-frames.json'
    save(path,rec)
    print('Verified',count*4,'images',flush=True)
    film=dict(source=DIGEST,frames=count,rate=RATE,layout=CAMS,cell=[W,H],registration=sha(path),
        encoder=sha(__file__),shared=sha(HERE.parent/'combined/film.py'),cuts=CUTS,
        preview=bool(opts.test),stills=assemble(folder,count),files={},
        note='Four tiles per image. Both directions encoded from source PNGs in order, each scene frame once. No time stretch or optical interpolation.')
    for reverse in (False,True):
        direction='reverse'if reverse else 'forward'
        movie=render(folder,reverse,count)
        film['files'][direction]=movie
        print(direction,movie['bytes'],flush=True)
    save(folder/'film.json',film)
    result=dict(source=DIGEST,verify=sha(HERE.parent/'combined/decode.py'),encode=sha(folder/'film.json'),results={},
        limit='Decoded RGB at half resolution against the corresponding rendered tile. Hashes and frame times verify provenance and order. Similar neighbouring poses may be indistinguishable. Visual assessment remains separate.')
    for direction,d in film['files'].items():
        movie=folder/d['file']
        assert d['sha256']==sha(movie)
        result['results'][direction]=decode(movie,1,count,RATE,CAMS,2,(W,H),location,rec['sequences'])
    save(folder/'decode.json',result)
    print('Checked both directions',flush=True)
if __name__=='__main__':main()
