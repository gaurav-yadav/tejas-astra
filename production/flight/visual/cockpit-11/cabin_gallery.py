"""Pack local V82/V83 renders or verify the checked-in comparison without Blender."""
import argparse
import json
from pathlib import Path
import re

from PIL import Image

import stills
import gallery as c08
from gallery import fingerprint,sha,require,preview
import publish as c09
from rim_parts import upper

HERE = Path(__file__).resolve().parent
ROOT = upper.ROOT
OUT = ROOT/'production/evidence/cockpit-10'
MODEL = upper.SOURCE.with_name('Tejas-Mk1-V83.blend')
SPECS = {job:(w,s) for w,s,jobs in stills.GROUPS.values() for job in jobs}


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def header():
    pilot = stills.study.seated_angles
    pilot.parameters()
    c08record = read(c08.REVIEW/'captures.json')
    receipt = read(OUT/'manifest.json')
    timeline = read(OUT/'motion.json')
    require(receipt['v82']==upper.V82==sha(upper.SOURCE),'Wrong V82 parent')
    require(sha(MODEL)==receipt['aircraft_sha256']==timeline['aircraft_sha256'] and
            timeline['frames']==673,'Wrong V83 aircraft')
    page = (OUT/'review.html').read_text(encoding='utf8')
    jobs = re.search(r'const jobs\s*=\s*(\[.*?\]);',page,re.S)
    require(jobs and json.loads(jobs.group(1))==list(stills.JOBS)==list(SPECS)
            and len(SPECS)==39,'Review routes')
    images = {}
    for view in ('lap','left','right','pilot'):
        shot = c08record['r3'][view]
        require(sha(c08.GAME/shot['file'])==shot['sha256'] and shot['file'].split('.')[0] in page,view)
        images[view] = shot
    return dict(aircraft=dict(before=upper.V82,after=receipt['aircraft_sha256']),
                cabin=sha(HERE/'stills.py'),render=sha(upper.C08/'render.py'),
                study=sha(upper.C09/'study.py'),reverse=sha(upper.C09/'reverse.py'),
                views=sha(pilot.VIEWS),angles=sha(pilot.SCRIPT),eye=sha(upper.C08/'cameras.py'),
                r3=images)


def check_job(job,pair):
    view = job.split('.')[0]
    settings = pair['settings']
    require(settings['view']==job and pair['matched']==fingerprint(settings) and
            pair['bounce']==stills.light(view),job+' settings')
    width,samples = SPECS[job]
    require(settings['size'][0]==width and settings['samples']==samples,job+' capture resolution')
    require(settings['frame']==(73 if view.startswith(('above','crew','farSide')) else 1),job+' pose')
    c09.matched_pose(job,pair)
    if view in stills.study.seated_angles.ANGLES:
        c08.check_eye(settings)
    if view in ('pilot','left','right','lap'):
        # Only the daylight comparison shares the R3 raster. Lap at night
        # uses the night group's width and the same 43:18 camera.
        require(settings['size']==[width,round(width*1440/3440)],job+' image aspect')
        if job.endswith('.day'):
            require(settings['size']==[3440,1440],job+' game framing')
        prev = read(c08.REVIEW/'captures.json')['pairs'][view+'.day']['settings']
        require(prev['pose']==settings['pose'] and prev['lens']==settings['lens'],job+' framing')


def verify():
    info = read(OUT/'captures.json')
    pairs = info.pop('pairs')
    require(info==header() and list(pairs)==list(SPECS),'Missing or stale comparisons')
    paths = set()
    for job,row in pairs.items():
        check_job(job,row)
        for side in c08.SIDES:
            path = OUT/'frames'/(job+'.'+side+'.webp')
            paths.add(path)
            item = row[side]
            require(sha(path)==item['webp'] and re.fullmatch('[0-9a-f]{64}',item['png'])
                    and item['seconds']>0,path)
            with Image.open(path) as image:
                require(image.size==tuple(row['settings']['size']) and image.format=='WEBP',path)
                image.load()
                require(max(v for _,v in image.getextrema())>10,'Empty '+str(path))
    standard = pairs['lap.day']['settings']['settings'][-2]
    for job,row in pairs.items():
        delta = {'linerL.night':1.5,'linerR.night':1.5,'seat.night':3.}.get(job,0.)
        require(abs(row['settings']['settings'][-2]-standard-delta)<1e-5,job+' exposure')
    for a,b in [('seat.day','seat.night'),('portIdle.day','portFull.day'),('seat.day','softSeat.day'),
                ('lap.day','lap.night'),('linerR.day','softR.day'),('linerL.day','softL.day'),
                ('linerR.day','linerR.night'),('linerL.day','linerL.night')]:
        require(all(pairs[a]['settings'][k]==pairs[b]['settings'][k] for k in ('pose','lens')),a)
    require(paths==set((OUT/'frames').glob('*.webp')),'Unexpected frames')
    print('PASS V83',len(pairs),'pairs and',len(info['r3']),'original R3 views')


def pack(folder,partial):
    folder = folder.resolve()
    require(folder.is_relative_to(ROOT/'.research'),'Use a local comparison folder')
    data = header()
    pairs = data['pairs'] = {}
    (OUT/'frames').mkdir(parents=True,exist_ok=True)
    for job in stills.JOBS:
        if partial and any(not f.is_file() or 'cabin' not in read(f)
                           for f in (folder/s/(job+'.json') for s in c08.SIDES)):
            continue
        pair = {}
        for side in c08.SIDES:
            info = c08.source(folder,job,data,side)
            require(all(info[k]==data[k] for k in ('cabin','study','reverse')),job+' stale capture')
            attrs = {k:info[k] for k in ('settings','input','moving','matched','bounce')}
            if pair:
                require(all(pair[k]==v for k,v in attrs.items()),job+' mismatched capture')
            else:
                pair.update(attrs)
                check_job(job,pair)
            path = OUT/'frames'/(job+'.'+side+'.webp')
            output = preview(folder/side/(job+'.png'),path,pair['settings']['size'])
            pair[side] = dict(png=info['image'],webp=output,seconds=info['seconds'])
        pairs[job] = pair
    print('V83 packed',len(pairs),'pairs')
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
