"""Compare V85 and V86, linking existing V85 frames directly for the 51 shared shots."""
from pathlib import Path
import argparse
import json
import re

from PIL import Image
import edge_views as view
from edge_views import spec,v85
import station_gallery as previous
from station_gallery import c08,c09,sha,require,read,preview,fingerprint

OUT=spec.PARENT.parent/'cockpit-17'
MODEL=spec.SOURCE.with_name('Tejas-Mk1-V86.blend')
SPEC={job:(w,n) for w,n,jobs in view.GROUPS.values() for job in jobs}
POSE=('settings','input','moving','matched')


def base():
    data=read(spec.PARENT/'captures.json')
    pairs=data.pop('pairs')
    require(data==previous.header() and data['aircraft']['after']==spec.V85,'Recheck V85')
    return data,pairs


def header(old):
    summary=read(OUT/'manifest.json')
    motion=read(OUT/'motion.json')
    require(sha(MODEL)==summary['aircraft_sha256']==motion['aircraft_sha256']
            and motion['frames']==673 and summary['v85']==spec.V85,'V86 source')
    require(set(summary['parts'])==set(spec.MESHES) and
            tuple(summary['curves']['tapered'])==spec.PIPING,'Revised objects')
    page=(OUT/'review.html').read_text(encoding='utf8')
    for key,expected in [('jobs',view.JOBS),('localPairs',view.NEW)]:
        match=re.search(r'const '+key+r'\s*=\s*(\[.*?\]);',page,re.S)
        require(match and json.loads(match.group(1))==list(expected),key+' index')
    require(list(SPEC)==list(view.JOBS) and len(view.REPEAT)==51 and
            len(view.NEW)==12 and all(name in page for name in c08.SHOTS.values()),'Routes')
    return dict(old,aircraft=dict(before=spec.V85,after=summary['aircraft_sha256']),
                edge=sha(Path(view.__file__)),prior_captures=sha(spec.PARENT/'captures.json'))


def frame(job,side):
    if side=='before' and job in view.REPEAT:
        return spec.PARENT/'frames'/(job+'.after.webp')
    return OUT/'frames'/(job+'.'+side+'.webp')


def setup(job,pair,prior):
    if job in view.REPEAT:
        previous.check_job(job,pair)
        require(all(pair[k]==prior[job][k] for k in POSE) and
                pair['before']==prior[job]['after'],job+' reused frame')
        return
    name=job.split('.')[0]
    width,samples=SPEC[job]
    s=pair['settings']
    outside=name in view.EXTERIOR
    aspect=1.24 if outside else view.DETAIL[name][-1]
    require(s['view']==job and fingerprint(s)==pair['matched'] and
            s['size']==[width,round(width/aspect)] and s['samples']==samples
            and s['frame']==(73 if outside else 1),job+' setup')
    c09.matched_pose(job,pair)


def verify():
    old,prior=base()
    data=read(OUT/'captures.json')
    pairs=data.pop('pairs')
    require(data==header(old) and list(pairs)==list(SPEC),'Missing or stale pairs')
    local=set()
    for job,pair in pairs.items():
        setup(job,pair,prior)
        for side in c08.SIDES:
            path=frame(job,side)
            if path.is_relative_to(OUT):
                local.add(path)
            record=pair[side]
            require(sha(path)==record['webp'] and re.fullmatch('[0-9a-f]{64}',record['png'])
                    and record['seconds']>0,path)
            with Image.open(path) as im:
                require(im.size==tuple(pair['settings']['size']) and im.format=='WEBP',path)
                im.load()
                require(max(n for _,n in im.getextrema())>10,'Blank '+str(path))
    require(len(local)==75 and local==set((OUT/'frames').glob('*.webp')),'Local images')
    for a,b in [('lidL.day','glassL.day'),('lidR.day','glassR.day'),
                ('portIdle.day','portFull.day'),('portIdle.night','portFull.night')]+[
                (job.split('.')[0]+'.day',job) for job in pairs if not job.endswith('.day')]:
        # Only the night grip is repeated. Use its V85 day camera for the pose test.
        x=(pairs if a in pairs else prior)[a]['settings']
        y=pairs[b]['settings']
        require(all(x[k]==y[k] for k in ('pose','lens')),a+' vs '+b)
        if a.startswith('portIdle.') and b.startswith('portFull.'):
            require(abs(y['grip'][0][3]-x['grip'][0][3]-.055)<1e-5,'Throttle travel')
    print('PASS V86',len(pairs),'matched pairs,',len(view.REPEAT),'linked V85 originals,',
          len(local),'local images,',len(data['r3']),'R3 and Phase 7 shots')


def pack(folder):
    folder=folder.resolve()
    require(folder.is_relative_to(spec.ROOT/'.research'),'Local research only')
    old,prior=base()
    data=header(old)
    pairs=data['pairs']={}
    (OUT/'frames').mkdir(parents=True,exist_ok=True)
    for job in view.JOBS:
        pair={}
        source='edge'
        if job in view.REPEAT:
            pair={k:prior[job][k] for k in POSE}
            pair['before']=prior[job]['after']
            source='views' if job in v85.NEW else 'shared'
        for side in c08.SIDES:
            if side in pair:
                continue
            info=c08.source(folder,job,data,side)
            require(info['views']==data[source] and info['study']==data['study']
                    and not info.get('neutral'),job+' stale capture')
            if not pair:
                pair.update({k:info[k] for k in POSE})
            require(all(pair[k]==info[k] for k in POSE),job+' mismatched capture')
            out=preview(folder/side/(job+'.png'),frame(job,side),pair['settings']['size'])
            pair[side]=dict(png=info['image'],webp=out,seconds=info['seconds'])
        setup(job,pair,prior)
        pairs[job]=pair
    (OUT/'captures.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf8')
    verify()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--renders',type=Path,help='Publish a replacement gallery from raw captures')
    args=parser.parse_args()
    if args.renders:
        pack(args.renders)
    else:
        verify()
