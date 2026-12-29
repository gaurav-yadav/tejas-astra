"""Package V85 and verify its links to V84, Phase 7 and the R3 game captures."""
from pathlib import Path
import argparse
import json
import re

from PIL import Image

import station_views as shots
from station_views import prior,station
import gallery as c08
import publish as c09
from gallery import sha,require,fingerprint,preview


ROOT=station.ROOT
OUT=ROOT/'production/evidence/cockpit-14'
MODEL=station.SOURCE.with_name('Tejas-Mk1-V85.blend')
SPEC={job:(w,n) for w,n,group in shots.GROUPS.values() for job in group}


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def header():
    angles=prior.study.seated_angles
    angles.parameters()
    receipt=read(OUT/'manifest.json')
    motion=read(OUT/'motion.json')
    require(sha(station.SOURCE)==receipt['v84']==station.V84,'V84 parent')
    require(sha(MODEL)==receipt['aircraft_sha256']==motion['aircraft_sha256']
            and motion['frames']==673,'V85 source')
    require(set(receipt['parts'])==set(station.NAMES),'Changed mesh list')
    page=(OUT/'review.html').read_text(encoding='utf8')
    jobs=re.search(r'const jobs\s*=\s*(\[.*?\]);',page,re.S)
    require(jobs and json.loads(jobs.group(1))==list(shots.JOBS)==list(SPEC)
            and len(SPEC)==72,'Viewer routes')
    old=read(c08.REVIEW/'captures.json')
    require(old['aircraft']['before']==receipt['phase7'],'Pilot baseline')
    originals={}
    for key,name in c08.SHOTS.items():
        shot=old['r3'][key]
        require(name in page and sha(c08.GAME/shot['file'])==shot['sha256'],key)
        image=c08.REVIEW/'frames'/(key+'.day.before.webp')
        record=old['pairs'][key+'.day']
        require(sha(image)==record['before']['webp'],image)
        originals[key]=record['before']['webp']
    return dict(aircraft=dict(before=receipt['v84'],after=receipt['aircraft_sha256']),
                phase7=dict(source=receipt['phase7'],originals=originals),r3=old['r3'],
                views=sha(Path(shots.__file__)),shared=sha(Path(prior.__file__)),
                render=sha(c08.HERE/'render.py'),study=sha(Path(prior.study.__file__)),
                angles=sha(angles.SCRIPT),eye=sha(c08.HERE/'cameras.py'),windows=sha(angles.VIEWS))


def check_job(job,pair):
    view=job.split('.')[0]
    s=pair['settings']
    width,n=SPEC[job]
    require(s['view']==job and fingerprint(s)==pair['matched'] and
            s['size'][0]==width and s['samples']==n and
            s['frame']==(73 if view in {'lidL','lidR','seatGuide'} else 1),job+' setup')
    c09.matched_pose(job,pair)
    if view in prior.study.seated_angles.ANGLES:
        c08.check_eye(s)
    if view in c08.SHOTS:
        old=read(c08.REVIEW/'captures.json')['pairs'][view+'.day']['settings']
        require(all(old[k]==s[k] for k in ('pose','lens')),job+' framing')
        require(s['size']==[width,round(width*1440/3440)],job+' aspect')
        if job.endswith('.day'):
            require(s['size']==[3440,1440],job+' resolution')


def verify():
    data=read(OUT/'captures.json')
    pairs=data.pop('pairs')
    require(data==header() and list(pairs)==list(SPEC),'Missing or stale pairs')
    old=read(station.PARENT/'captures.json')
    require(old['aircraft']['after']==station.V84,'Prior version')
    expected=set()
    for job,pair in pairs.items():
        check_job(job,pair)
        if job in shots.REPEAT:
            require(old['pairs'][job]['matched']==pair['matched'],job+' V84 framing')
        for side in c08.SIDES:
            path=OUT/'frames'/(job+'.'+side+'.webp')
            expected.add(path)
            record=pair[side]
            require(sha(path)==record['webp'] and re.fullmatch('[0-9a-f]{64}',record['png'])
                    and record['seconds']>0,path)
            with Image.open(path) as im:
                require(im.size==tuple(pair['settings']['size']) and im.format=='WEBP',path)
                im.load()
                require(max(n for _,n in im.getextrema())>10,'Empty '+str(path))
    require(expected==set((OUT/'frames').glob('*.webp')),'Unexpected frames')
    cameras=[('idle.day','mid.day'),('idle.day','slot.day'),
             ('portIdle.day','portFull.day'),('portIdle.night','portFull.night'),
             ('lidL.day','glassL.day'),('lidR.day','glassR.day')]
    cameras.extend(('clearance.day',view+'.day') for view in prior.study.STICK)
    cameras.extend((job.split('.')[0]+'.day',job) for job in pairs if not job.endswith('.day'))
    for a,b in cameras:
        x,y=pairs[a]['settings'],pairs[b]['settings']
        require(all(x[k]==y[k] for k in ('pose','lens')),a+' vs '+b)
        if a.startswith(('idle.','portIdle.')) and b.startswith(('mid.','slot.','portFull.')):
            travel=.0275 if b.startswith('mid.') else .055
            require(abs(y['grip'][0][3]-x['grip'][0][3]-travel)<1e-5,'Throttle travel')
    print('PASS V85',len(pairs),'pairs,',len(shots.REPEAT),'repeated framings and',
          len(data['r3']),'game and original pairs')


def pack(folder,partial):
    folder=folder.resolve()
    require(folder.is_relative_to(ROOT/'.research'),'Local review inputs only')
    data=header()
    pairs=data['pairs']={}
    (OUT/'frames').mkdir(parents=True,exist_ok=True)
    for job in shots.JOBS:
        if partial and any(not f.is_file() or 'views' not in read(f)
                           for f in (folder/s/(job+'.json') for s in c08.SIDES)):
            continue
        pair={}
        script='shared' if job in shots.REPEAT else 'views'
        for side in c08.SIDES:
            info=c08.source(folder,job,data,side)
            require(info['views']==data[script] and info['study']==data['study']
                    and not info.get('neutral'),job+' stale capture')
            attrs={k:info[k] for k in ('settings','input','moving','matched')}
            if pair:
                require(all(pair[k]==v for k,v in attrs.items()),job+' mismatched capture')
            else:
                pair.update(attrs)
                check_job(job,pair)
            path=OUT/'frames'/(job+'.'+side+'.webp')
            output=preview(folder/side/(job+'.png'),path,pair['settings']['size'])
            pair[side]=dict(png=info['image'],webp=output,seconds=info['seconds'])
        pairs[job]=pair
    print('V85 packed',len(pairs),'pairs')
    if not partial:
        (OUT/'captures.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf8')
        verify()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--renders',type=Path)
    parser.add_argument('--partial',action='store_true')
    args=parser.parse_args()
    if args.renders:
        pack(args.renders,args.partial)
    else:
        require(not args.partial,'Use --renders with --partial')
        verify()
