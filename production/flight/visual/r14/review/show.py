"""Assemble existing studio captures. Do not copy reference photography."""
from pathlib import Path
import hashlib,json,sys,subprocess
from PIL import Image
import landmarks as lm

root=Path.cwd()
hub=root/'production/evidence/mac-visual-r14'
previous=hub.with_name('mac-visual-r13')
out=hub/'views'
out.mkdir(exist_ok=True)
base=root/'.research/mac-visual-r14'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
scope=Path(__file__).with_name('scope.py')
files={k:json.loads((path/'study.json').read_text()) for k,path in [(13,previous),(14,hub)]}
for i,p in [(13,previous),(14,hub)]:assert sha(p/files[i]['file'])==files[i]['sha256']
clips={'downR':('shift',241,337),'downL':('return',469,565),'rollerL':('roll',145,233),'spin':('roll',577,657),'apronL':('tarmac2',577,657)}
records={}


def image(tag,k,f,rev=14):
    folder=base if rev==14 else base.with_name('mac-visual-r13')
    path=folder/'shots'/tag/f'{k}-{f:04d}.png'
    data=json.loads(path.with_suffix('.json').read_text())
    assert data['source']==files[rev]['sha256'] and data['image']==sha(path) and data['frame']==f
    if tag in ('track2','tarmac2'):
        assert data['wrapper']==sha(scope.with_name('track.py')) and abs(data['world_z'])<1e-6
    elif tag!='field' and not(k=='wheel' and f==145):assert data['wrapper']==sha(scope)
    return path,data


def film(k,refresh=False):
    tag,start,end=clips[k]
    seq=[image(tag,k,f)[1] for f in range(start,end+1)]
    assert all(a['size']==seq[0]['size'] for a in seq)
    dest=out/(k+'.mp4')
    if not dest.exists() or refresh:
        subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-framerate','24','-start_number',str(start),
              '-threads','2','-i',str(base/'shots'/tag/(k+'-%04d.png')),'-frames:v',str(len(seq)),
              '-an','-c:v','libx264','-threads','3','-g','12','-preset','medium','-crf','14',
              '-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],check=True)
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
          '-show_entries','stream=nb_read_frames,r_frame_rate,width,height','-count_frames',
          '-of','json',str(dest)]))['streams'][0]
    assert int(data['nb_read_frames'])==len(seq) and data['r_frame_rate']=='24/1'
    assert [data['width'],data['height']]==seq[0]['size']
    return dict(path='views/'+dest.name,hash=sha(dest),start=start,end=end,decoded=data,
                first=seq[0],images=[m['image']for m in seq])


def still(tag,k,f,rev=14):
    path,data=image(tag,k,f,rev)
    name=('close-' if tag=='near' else '')+f'{rev}-{k}-{f:03d}.webp'
    if name in records:
        assert records[name]['stamp']['image']==data['image']
        return 'views/'+name
    dest=out/name
    with Image.open(path) as im:im.save(dest,quality=97,method=4)
    records[name]=dict(path='views/'+name,digest=sha(dest),stamp=data)
    return 'views/'+name


def pack():
    check=json.loads((base/'candidateA.json').read_text())
    assert check['source']==files[14]['sha256'] and check['script']==sha(scope.with_name('probe.py'))
    assert not check['contacts'] and check['checked']==221701
    report={k:v for k,v in check.items() if k!='measurements'}
    report['moving_count']=sum(map(len,report['assemblies'].values()))
    report['fixed_count']=len(report['static'])
    report['poses']={k:v['wheels']for k,v in check['measurements'].items() if k in [
        '145','241','250','251','264','265','289','306','314','316','337','469','491',
        '493','500','517','542','556','565','577','589','601','657','673']}
    (hub/'surface-check.json').write_text(json.dumps(report,indent=1)+'\n')
    paired=json.loads((base/'both-selection.json').read_text())
    assert paired['source']==files[14]['sha256'] and not paired['contacts']
    assert paired['script']==sha(scope.with_name('probe.py')) and paired['wrapper']==sha(scope.with_name('paired.py'))
    assert len(paired['inside'])==6 and paired['inside']==paired['pair']
    (hub/'tank-check.json').write_text(json.dumps(paired,indent=1)+'\n')
    presentations={k:film(k,k=='apronL')for k in clips}
    compare={}
    for k,v in lm.frames.items():
        file=still('field',k,v['pose'])
        capture=records[Path(file).name]['stamp']
        local=root/'References'/v['source']
        with Image.open(local) as im:dimensions=im.size
        entry=dict(v,art=file,photo='../../../References/'+v['source'],original=dimensions,
                   rim=capture['model_fixed'][:2],projected=capture['model_wheels'] if v['tyres'] else [])
        compare[k]=entry
        records[Path(file).name]['photo_digest']=sha(local)
    pairs={}
    for k,poses in {'wellL':[306,500],'wellR':[289,302,306,308,312,337,500,517],
                    'downR':[289,306,500,517]}.items():
        for f in poses:
            a,b=still('pair',k,f,13),still('firsta',k,f)
            before,after=[records[Path(x).name]['stamp']for x in (a,b)]
            assert a!=b and before['size']==after['size'] and before['samples']==after['samples']
            assert max(abs(x-y)for t,u in zip(before['transform'],after['transform'])for x,y in zip(t,u))<1e-6
            pairs[k+str(f)]=dict(k=k,f=f,before=a,after=b)
    stills={}
    for tag,k,poses in [
        ('track2','ground',[145,169,193,217,233,577,589,601,625,641,657]),
        ('track2','apron',[577,589,601,625,641,657]),
        ('track2','floorPair',[257,269,281,289,297,306,499,507,517,529,541,553]),
        ('track2','rearFloorPair',[269,281,289,297,306,499,507,517,529,541,553]),
        ('plate','stance',[1,157,181,193,217,577,589,601,657]),
        ('plate','frontWell',[241,265,289,306,316,337,491,517,542,565]),
        ('plate','wheel',[145,169,217,314,542,565,601,657]),
        ('plate','mainL',[1,157,601]),('plate','mainR',[1,157,601]),
        ('plate','underLPair',[1,289,337,517,589]),('plate','underRPair',[1,289,337,517,589]),
        ('firsta','underL',[289,517]),('firsta','underR',[289,517]),
        ('firsta','rollerL',[157,181,601]),('firsta','spin',[145,193,217,577,589,601,641,657])]:
        stills[k]={str(f):still(tag,k,f) for f in poses}
    for k in ['wellL','wellR']:
        stills[k]={str(f):still('near',k,f) for f in [289,302,304,306,308,310,312,495,497,499,500,501,503,505]}
    meta=dict(parent=files[13]['sha256'],source=files[14]['sha256'],movies=presentations,stills=records)
    (hub/'captures.json').write_text(json.dumps(meta,indent=1)+'\n')
    movies={k:{x:m[x] for x in ['path','start','end']} for k,m in presentations.items()}
    data=dict(movies=movies,source=compare,pairs=pairs,detail=stills)
    (hub/'views.js').write_text('const REVIEW='+json.dumps(data,indent=1)+';\n')
    print(len(compare),'reference comparisons,',len(records),'stills,',len(pairs),'pairs,',len(movies),'movies')


if __name__=='__main__':
    if len(sys.argv)>1:
        for k in sys.argv[1:]:print(k,film(k,True)['decoded'])
    else:pack()
