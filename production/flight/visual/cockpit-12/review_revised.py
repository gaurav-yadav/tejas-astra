"""Pack local V83 and V84 renders, or verify the saved gallery without Blender."""
import argparse
import json
from pathlib import Path
import re

from PIL import Image

import art_views as shots
import gallery as c08
import publish as c09
from gallery import sha, require, fingerprint, preview

ROOT = shots.controls.ROOT
OUT = ROOT/'production/evidence/cockpit-12'
MODEL = shots.controls.SOURCE.with_name('Tejas-Mk1-V84.blend')
SPEC = {job:(w,n) for w,n,group in shots.GROUPS.values() for job in group}
ORIGINAL = shots.reverse.JOBS
NEUTRAL = shots.GROUPS['neutral'][2]


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def header():
    pilot = shots.study.seated_angles
    pilot.parameters()
    src = shots.controls.SOURCE
    receipt = read(OUT/'manifest.json')
    motion = read(OUT/'motion.json')
    require(sha(src)==receipt['v83']==shots.controls.V83,'V83 parent')
    require(sha(MODEL)==receipt['aircraft_sha256']==motion['aircraft_sha256']
            and motion['frames']==673,'V84 source')
    require(set(receipt['parts'])==set(shots.controls.NAMES),'Object set')
    page = (OUT/'review.html').read_text(encoding='utf8')
    jobs = re.search(r'const jobs\s*=\s*(\[.*?\]);',page,re.S)
    require(jobs and json.loads(jobs.group(1))==list(shots.JOBS)==list(SPEC) and
            len(SPEC)==55,'Viewer routes')
    references = read(c08.REVIEW/'captures.json')['r3']
    for key,name in c08.SHOTS.items():
        shot = references[key]
        require(name in page and sha(c08.GAME/shot['file'])==shot['sha256'],key)
    return dict(aircraft=dict(before=receipt['v83'],after=receipt['aircraft_sha256']),
                views=sha(Path(shots.__file__)),render=sha(c08.HERE/'render.py'),
                study=sha(Path(shots.study.__file__)),reverse=sha(Path(shots.reverse.__file__)),
                angles=sha(pilot.SCRIPT),eye=sha(c08.HERE/'cameras.py'),r3=references,
                windows=sha(pilot.VIEWS))


def check_job(job,pair):
    view = job.split('.')[0]
    settings = pair['settings']
    width,n = SPEC[job]
    require(settings['view']==job and fingerprint(settings)==pair['matched'] and
            settings['size'][0]==width and settings['samples']==n and
            settings['frame']==(73 if view=='seatGuide' else 1),job+' setup')
    require(pair['neutral']==(job in NEUTRAL),job+' material')
    c09.matched_pose(job,pair)
    if view in shots.study.seated_angles.ANGLES:
        c08.check_eye(settings)
    if view in c08.SHOTS:
        prior = read(c08.REVIEW/'captures.json')['pairs'][view+'.day']['settings']
        require(all(prior[k]==settings[k] for k in ('pose','lens')),job+' framing')
        require(settings['size']==[width,round(width*1440/3440)],job+' image aspect')
        if job.endswith('.day'):
            require(settings['size']==[3440,1440],job+' resolution')
    if job in ORIGINAL:
        prior = read(OUT.parent/'cockpit-09/captures.json')['pairs'][job]
        require(prior['matched']==pair['matched'],job+' historical comparison')


def verify():
    data = read(OUT/'captures.json')
    pairs = data.pop('pairs')
    require(data==header() and list(pairs)==list(SPEC),'Missing or stale pairs')
    expected = set()
    for job,row in pairs.items():
        check_job(job,row)
        for side in c08.SIDES:
            path = OUT/'frames'/(job+'.'+side+'.webp')
            expected.add(path)
            record = row[side]
            require(sha(path)==record['webp'] and re.fullmatch('[0-9a-f]{64}',record['png'])
                    and record['seconds']>0,path)
            with Image.open(path) as im:
                require(im.size==tuple(row['settings']['size']) and im.format=='WEBP',path)
                im.load()
                require(max(n for _,n in im.getextrema())>10,'Empty '+str(path))
    require(expected==set((OUT/'frames').glob('*.webp')),'Unexpected frames')
    for a,b in [('idle.day','slot.day'),('portIdle.day','portFull.day'),
                ('feet.day','feet.rake'),('grip.day','grip.rake'),('grip.day','grip.night'),
                ('bank.day','bank.night'),('bank.day','bank.rake'),('lap.day','lap.night'),
                ('reverse.day','return.day')]+[('clearance.day',k+'.day') for k in shots.study.STICK]:
        x,y = pairs[a]['settings'],pairs[b]['settings']
        require(all(x[k]==y[k] for k in ('pose','lens')),a+' vs '+b)
        if b in ('slot.day','portFull.day'):
            require(abs(y['grip'][0][3]-x['grip'][0][3]-.055)<1e-5,'Throttle travel')
    print('PASS V84',len(pairs),'matched pairs,',len(ORIGINAL),'repeat views and',
          len(data['r3']),'R3 originals')


def pack(folder,partial):
    folder = folder.resolve()
    require(folder.is_relative_to(ROOT/'.research'),'Local review inputs only')
    data = header()
    pairs = data['pairs'] = {}
    (OUT/'frames').mkdir(parents=True,exist_ok=True)
    for job in shots.JOBS:
        script = 'reverse' if job in ORIGINAL else 'views'
        if partial and any(not f.is_file() or script not in read(f)
                           for f in (folder/s/(job+'.json') for s in c08.SIDES)):
            continue
        pair = {}
        for side in c08.SIDES:
            info = c08.source(folder,job,data,side)
            require(info[script]==data[script] and info['study']==data['study'],job+' stale capture')
            attrs = {k:info[k] for k in ('settings','input','moving','matched')}
            attrs['neutral'] = info.get('neutral',False)
            if pair:
                require(all(pair[k]==v for k,v in attrs.items()),job+' mismatched capture')
            else:
                pair.update(attrs)
                check_job(job,pair)
            path = OUT/'frames'/(job+'.'+side+'.webp')
            output = preview(folder/side/(job+'.png'),path,pair['settings']['size'])
            pair[side] = dict(png=info['image'],webp=output,seconds=info['seconds'])
        pairs[job] = pair
    print('V84 packed',len(pairs),'pairs')
    if not partial:
        (OUT/'captures.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf8')
        verify()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--renders',type=Path)
    parser.add_argument('--partial',action='store_true')
    args = parser.parse_args()
    if args.renders:
        pack(args.renders,args.partial)
    else:
        require(not args.partial,'Use --renders with --partial')
        verify()
