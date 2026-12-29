"""Pack or check the matched V82 pilot review. Source PNGs stay in .research."""
from pathlib import Path
import argparse
import json
import re
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import geometry
import study
import gallery as prior
from gallery import sha, require, fingerprint, SIDES

ROOT = geometry.ROOT
OUT = ROOT/'production/evidence/cockpit-09'
SOURCE = geometry.INPUT.with_name('Tejas-Mk1-V82.blend')
GAME = prior.GAME/'05-stick.jpg'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def header():
    manifest = read(OUT/'manifest.json')
    motion = read(OUT/'motion.json')
    aircraft = dict(before=sha(geometry.INPUT),after=sha(SOURCE))
    require(aircraft['before']==geometry.V81==manifest['v81'],'V81')
    require(aircraft['after']==manifest['aircraft_sha256']==motion['aircraft_sha256'],'V82')
    require(sha(GAME)==read(prior.REVIEW/'captures.json')['r3']['lap']['sha256'],'Original game frame')
    page = (OUT/'review.html').read_text(encoding='utf8')
    jobs = re.search(r'const jobs = (\[.*?\]);',page,re.S)
    require(jobs and json.loads(jobs.group(1))==list(study.JOBS) and
            len(set(study.JOBS))==26 and 'cockpit/05-stick.jpg' in page,'Review routes')
    study.seated_angles.parameters()
    return dict(aircraft=aircraft,render=sha(geometry.C08/'render.py'),
                study=sha(HERE/'study.py'),r3=sha(GAME),views=sha(study.seated_angles.VIEWS),
                angles=sha(study.seated_angles.SCRIPT),pilot=sha(geometry.C08/'cameras.py'))


def matched_pose(job,rec):
    view = job.split('.')[0]
    require(tuple(rec['input'])==study.STICK.get(view,(0.,0.)),job+' pose')
    require(set(rec['moving'])==set(geometry.MOVING),job+' moving set')
    require(all(np.isfinite(np.asarray(v)).all() and np.shape(v)==(4,4)
                for v in rec['moving'].values()),job+' matrix')


def pair(src,out,job,meta):
    result = {}
    for side in SIDES:
        rec = prior.source(src,job,meta,side)
        matched_pose(job,rec)
        require(rec['study']==meta['study'],job+' study revision')
        props = {key:rec[key] for key in ('settings','matched','input','moving')}
        if result:
            require(all(result[k]==v for k,v in props.items()),job+' controls, lighting or view differ')
        else:
            result.update(props)
        dst = out/'frames'/(job+'.'+side+'.webp')
        webp = prior.preview(src/side/(job+'.png'),dst,rec['settings']['size'])
        result[side] = dict(png=rec['image'],webp=webp,seconds=rec['seconds'])
    return result


def verify(out):
    data = read(out/'captures.json')
    shots = data.pop('pairs')
    require(header()==data and list(shots)==list(study.JOBS),'Stale capture set')
    expected = set()
    for job,row in shots.items():
        props = row['settings']
        require(props['view']==job and fingerprint(props)==row['matched'],job+' capture')
        matched_pose(job,row)
        for side in SIDES:
            path = out/'frames'/(job+'.'+side+'.webp')
            expected.add(path)
            require(sha(path)==row[side]['webp'] and row[side]['seconds']>0,path)
            with Image.open(path) as image:
                require(image.size==tuple(props['size']) and image.format=='WEBP',path)
                image.load()
    require(expected==set((out/'frames').glob('*.webp')),'Unexpected comparison frames')
    fixed = shots['clearance.day']
    for view in study.STICK:
        row = shots[view+'.day']
        require(row['settings']['pose']==fixed['settings']['pose'] and
                row['settings']['lens']==fixed['settings']['lens'],'Motion camera moved')
        if view!='clearance':
            require(all(row['moving'][k]!=fixed['moving'][k] for k in geometry.MOVING),'Static grip')
    require(len({fingerprint(shots[v+'.day']['moving']) for v in study.STICK})==5,'Duplicate gesture')
    print('PASS C09',len(shots),'matched pairs, five distinct stick poses and the R3 frame')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--renders',type=Path,help='Raw before and after folders under .research')
    cli.add_argument('--output',type=Path,default=OUT)
    cli.add_argument('--partial',action='store_true',help='Pack only finished pairs without publishing an index')
    args = cli.parse_args()
    out = args.output.resolve()
    scratch = ROOT/'.research'
    require(out==OUT or out.is_relative_to(scratch),out)
    if not args.renders:
        require(not args.partial,'Use --renders for a partial conversion')
        verify(out)
        return
    src = args.renders.resolve()
    require(src.is_relative_to(scratch),src)
    meta = header()
    (out/'frames').mkdir(parents=True,exist_ok=True)
    pairs = {}
    for job in study.JOBS:
        if args.partial and any(not (src/side/(job+'.json')).exists() or
                'study' not in read(src/side/(job+'.json')) for side in SIDES):
            continue
        pairs[job] = pair(src,out,job,meta)
    if args.partial:
        print('Packed',len(pairs),'finished pairs')
    else:
        (out/'captures.json').write_text(json.dumps(dict(meta,pairs=pairs),indent=2)+'\n',encoding='utf8')
        verify(out)


if __name__=='__main__':
    main()
