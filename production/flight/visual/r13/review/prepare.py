"""Publish native Blender pictures and an offline reel of every sampled screen change.
For each of the 673 presentation frames show the latest actual panel render at or
before that frame. This holds poses at the authored cadence with no optical flow.
"""
from pathlib import Path
import json,hashlib,subprocess,sys,bisect
from PIL import Image

pwd=Path.cwd()
ev=pwd/'production/evidence/mac-visual-r13'
prev=ev.with_name('mac-visual-r12')
path=pwd/'.research/mac-visual-r13/shots'
images=ev/'views'
images.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
files={k:json.loads((d/'study.json').read_text()) for k,d in [(12,prev),(13,ev)]}
for n,base in [(12,prev),(13,ev)]:
    assert files[n]['sha256']==sha(base/files[n]['file'])
manifest=json.loads((ev/'manifest.json').read_text())
times=manifest['samples']
assert times==sorted(set(times)) and times[0]==1 and times[-1]==673
assert sha(ev/'inputs.json')==manifest['inputs']
assert sha(ev/'../../flight/cockpit/instruments/samples.js')==manifest['source']['samples.js']
record=dict(source=files[13]['sha256'],parent=files[12]['sha256'],stills={})
stills={}


def frame(tag,stem,n=13):
    root=path if n==13 else path.parent.with_name('mac-visual-r12')/'shots'
    pic=root/tag/(stem+'.png')
    m=json.loads(pic.with_suffix('.json').read_text())
    assert m['source']==files[n]['sha256'] and sha(pic)==m['image'] and m['frame']==int(stem.split('-')[-1])
    return pic,m


def still(tag,stem,n=13):
    pic,m=frame(tag,stem,n)
    lens=stem.rsplit('-',1)[0]
    key={12:'previous'}[n] if n==12 else lens
    if tag=='demo':key+='Preview'
    root={'seated':'flight','demo':'cockpit','panelbase':'prior','raised':'lift','pair':'exterior','film':'step'}[tag]
    if tag=='film':key='track'
    name=root+'-'+stem+'.webp'
    dest=images/name
    with Image.open(pic) as im:im.save(dest,quality=98,method=5)
    summary=dict(file='views/'+name,digest=sha(dest),**m)
    record['stills'][name]=summary
    stills.setdefault(key,{})[str(m['frame'])]=summary['file']


def film():
    target=images/'screens.mp4'
    rendered=[]
    stamp=[]
    for f in times:
        pic,m=frame('film',f'panel-{f:04d}')
        assert m['size']==[1056,594] and m['samples']==4 and m['lens']=='panel'
        rendered.append(pic)
        stamp.append(m['image'])
    if not target.exists():
        holds=path/'holds'
        holds.mkdir(exist_ok=True)
        for f in range(1,674):
            source=rendered[bisect.bisect_right(times,f)-1]
            link=holds/f'{f:04d}.png'
            if not link.exists():link.symlink_to(Path('..')/source.relative_to(path))
            assert link.resolve()==source.resolve()
        args=['ffmpeg','-nostdin','-v','error','-framerate','24','-threads','2',
            '-start_number','1','-i','holds/%04d.png','-an','-frames:v','673','-c:v',
            'libx264','-threads','3','-preset','medium','-pix_fmt','yuv420p','-g','12',
            '-crf','13','-movflags','+faststart','-f','mp4','pipe-work.tmp']
        subprocess.run(args,cwd=path,check=True)
        (path/'pipe-work.tmp').replace(target)
    check=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-count_frames','-show_entries','stream=nb_read_frames,r_frame_rate,width,height','-of','json',str(target)]))['streams'][0]
    assert check['nb_read_frames']=='673' and check['r_frame_rate']=='24/1'
    assert [check['width'],check['height']]==[1056,594]
    record['motion']=dict(file='views/'+target.name,digest=sha(target),decoded=check,
         samples=times,images=stamp,representative=frame('film','panel-0373')[1],
         method='Every sampled panel pose rendered in Blender, then held until the next sampled pose.')


if __name__=='__main__':
    for tag in ('seated','demo'):
        for pic in sorted((path/tag).glob('*.png')):
            if tag=='seated' and pic.stem=='high-0373':continue
            still(tag,pic.stem)
    still('raised','high-0373')
    assert record['stills']['lift-high-0373.webp']['camera_type']=='PERSP'
    still('panelbase','panel-0373',12)
    a,b=(record['stills'][k+'-panel-0373.webp'] for k in ['prior','flight'])
    assert a['size']==b['size'] and a['samples']==b['samples'] and a['transform']==b['transform']
    assert len(record['stills'])==24
    if 'stills' not in sys.argv:
        for lens in ('hingeL','hingeR'):still('pair',lens+'-0373')
        for f in (250,251,264,265,289,313,314,315,316,490,491,492,493,517,541,542,555,556):
            assert f in times
            still('pair',f'downR-{f:04d}')
            still('film',f'panel-{f:04d}')
        assert len(record['stills'])==62
    (ev/'views.js').write_text('const CARDS='+json.dumps(stills,indent=1)+';\nconst STOPS='+json.dumps(times)+';\n')
    if not set(sys.argv).intersection({'stills','pairs'}):
        film()
        (ev/'captures.json').write_text(json.dumps(record,indent=1)+'\n')
    print(len(record['stills']),'stills. Film:',record.get('motion',{}).get('decoded','not requested'))
