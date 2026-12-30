"""Check two fixed cameras through nine V92 visual throttle positions."""
import argparse
import json
from math import isfinite
from pathlib import Path

import power_views as views
from deck_gallery import MODEL, OUT, c08, fingerprint, preview, read, require, sha, spec
from inspection import photo

INDEX = OUT/'travel.json'
DIR = OUT/'travel'


def validate(job, data, base, step, idle, full):
    r = data['settings']
    require(fingerprint(r) == data['matched'] and r.get('view') == job, job+' fingerprint')
    grip = r.get('grip')
    require(isinstance(grip, list) and len(grip) == 4 and
            all(isinstance(row, list) and len(row) == 4 for row in grip), job+' transform')
    require(data['input'] == base['input'] and data['moving'] == base['moving'] and
            r == dict(base['settings'], grip=r['grip'], view=job), job+' camera, lighting or stick')
    for i, row in enumerate(grip):
        for j, value in enumerate(row):
            target = idle[i][j] + step/8*(full[i][j]-idle[i][j])
            require(type(value) in (float, int) and isfinite(value) and
                    abs(value-target)<1.e-6, job+' grip position')
    return grip


def receipt(folder=None):
    capture = OUT/'captures.json'
    source = read(capture)
    base = source['pairs']
    aircraft = read(OUT/'manifest.json')['aircraft_sha256']
    require(sha(MODEL) == aircraft == source['aircraft']['after'], 'Wrong V92')
    idle, full = (base[k]['settings']['grip'] for k in ('portIdle.day', 'portFull.day'))
    require(abs(full[0][3]-idle[0][3]-.055)<1.e-6 and
            all(idle[i][j] == full[i][j] for i in range(4) for j in range(4) if (i,j)!=(0,3)),
            'Unexpected endpoint poses')
    driver = sha(Path(views.__file__))
    if folder:
        folder = folder.resolve()
        require(folder.is_relative_to(spec.ROOT/'.research'), 'Project-local renders only')
        DIR.mkdir(exist_ok=True)
    saved = {} if folder else read(INDEX)['poses']
    poses = {}
    files = set()
    for camera, original in views.CAMERAS.items():
        anchor = base[original]
        for step in range(9):
            key = f'{camera}{step}'
            job = views.REUSE.get((camera, step), key+'.day')
            if job in base:
                info = base[job]
                path = OUT/'frames'/(job+'.after.webp')
                image = info['after']
            else:
                require(views.JOBS[job] == (camera, step), job)
                path = DIR/(key+'.webp')
                files.add(path)
                if folder:
                    info = c08.source(folder, job, source, 'after')
                    require(info['views']==driver and info['study']==source['study'] and
                            info['step']==step and not info.get('neutral'), job+' source')
                    validate(job, info, anchor, step, idle, full)
                    webp = preview(folder/'after'/(job+'.png'), path, anchor['settings']['size'])
                    image = dict(png=info['image'], webp=webp, seconds=info['seconds'])
                else:
                    r = saved[key]
                    image = r['image']
                    info = dict(anchor, matched=r['matched'],
                                settings=dict(anchor['settings'], grip=r['grip'], view=job))
            grip = validate(job, info, anchor, step, idle, full)
            photo(path, image, anchor['settings']['size'])
            poses[key] = dict(frame=str(path.relative_to(OUT).as_posix()), grip=grip,
                              matched=info['matched'], image=image)
    require(all(poses[f'eye{i}']['grip']==poses[f'slot{i}']['grip'] for i in range(9)),
            'Two different grips at the same step')
    require(len(files)==15 and set(DIR.glob('*.webp'))==files, 'Missing or extra travel frames')
    for cam in views.CAMERAS:
        require(len({poses[f'{cam}{i}']['image']['webp'] for i in range(9)})==9, 'Repeated '+cam)
    return dict(aircraft=aircraft, captures=sha(capture), driver=driver, poses=poses)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--renders', type=Path, help='Publish the original V92 motion captures')
    args = cli.parse_args()
    if args.renders:
        INDEX.write_text(json.dumps(receipt(args.renders), indent=2, allow_nan=False)+'\n', encoding='utf8')
    require(receipt() == read(INDEX), 'Stale travel capture')
    print('PASS V92 visual throttle, 9 paired positions, 3 original views, 15 new captures')
