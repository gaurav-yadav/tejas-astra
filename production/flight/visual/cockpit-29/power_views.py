"""Capture the V92 grip on its existing visual track at eight equal intervals.

The two endpoints from the estimated pilot eye and one mid-travel close-up
already exist in the main comparison. Keep those three originals.
"""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT/'production/evidence/cockpit-29'
CAMERAS = {'eye': 'portIdle.day', 'slot': 'mid.day'}
REUSE = {('eye', 0): 'portIdle.day', ('eye', 8): 'portFull.day', ('slot', 4): 'mid.day'}
SIZE = {'eye': (2072, 40, 'METAL'), 'slot': (1700, 36, 'CPU')}
JOBS = {f'{camera}{i}.day': (camera, i) for camera in CAMERAS for i in range(9)
        if (camera, i) not in REUSE}


def shoot():
    import bpy
    sys.path[:0] = [str(HERE.parent/'cockpit-08'), str(HERE.parent/'cockpit-09')]
    import render
    import study

    args = sys.argv[sys.argv.index('--')+1:]
    metal = args[-2:] == ['--cycles-device', 'METAL']
    dest, width, samples, *jobs = args[:-2] if metal else args
    folder = Path(dest).absolute()
    model = Path(bpy.data.filepath)
    record = json.loads((OUT/'manifest.json').read_text(encoding='utf8'))
    if not (bpy.app.background and model.resolve() == model and folder.resolve() == folder
            and model.is_relative_to(ROOT/'.research') and folder.is_relative_to(ROOT/'.research')
            and model.stat().st_nlink == 1 and render.sha(model) == record['aircraft_sha256']):
        raise ValueError('Use an isolated V92 copy and fresh local capture directory')
    if not (jobs and len(set(jobs)) == len(jobs) and set(jobs) <= JOBS.keys()):
        raise ValueError('Use the new V92 travel angles')
    study.setup(render)
    for job in jobs:
        camera, step = JOBS[job]
        if SIZE[camera] != (int(width), int(samples), 'METAL' if metal else 'CPU'):
            raise ValueError('Match the original comparison setup')
        if any((folder/(job+ext)).is_symlink() for ext in ('.png','.json')):
            raise ValueError('Do not follow links')
        label = job.split('.')[0]
        # C08 uses the fitted pilot camera if present. Other power poses use
        # the stationary slot camera. Moving only this grip leaves the deck fixed.
        if camera == 'eye':
            render.PILOT[label] = render.PILOT['portIdle']
        render.POWER[label] = step/8
    render.JOBS = study.JOBS = tuple(JOBS)
    study.capture(render)
    for job in jobs:
        path = folder/(job+'.json')
        data = json.loads(path.read_text(encoding='utf8'))
        data.update(views=render.sha(Path(__file__)), step=JOBS[job][1])
        path.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n', encoding='utf8')


if __name__ == '__main__':
    shoot()
