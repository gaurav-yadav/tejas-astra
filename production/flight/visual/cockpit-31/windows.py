"""C31 · Render an unscaled window of the two C19 cameras and their mirrors."""
from pathlib import Path
import json
import sys
import bpy

ROOT = Path.cwd().resolve()
HERE = Path(__file__).resolve().parent
F = ROOT / 'production/flight/visual'
sys.path[:0] = [str(HERE), str(F/'cockpit-19')]
import sill_ends as part
import flank_views
import render

def shoot():
    source = Path(bpy.data.filepath)
    out, width, samples, *jobs = sys.argv[sys.argv.index('--')+1:]
    dest = Path(out).absolute()
    scene = bpy.context.scene
    part.check(bpy.app.background and '--disable-autoexec' in sys.argv and not bpy.data.libraries,
               'background process')
    for path in (source, dest):
        part.check(path.is_relative_to(ROOT/'.research') and path == path.resolve(), path)
    part.check('--cycles-device' not in jobs and not set(jobs).difference(
        {'elbowL.day', 'elbowR.day', 'postL.day', 'postR.day', 'endL.day', 'endR.day'}),
        'use CPU with the supplied camera names')
    if part.NAME in scene.objects:
        part.verify(scene)
        report = source.parent / 'sweep.json'
        part.check(report.is_file() and report.resolve() == report, 'run check_ends.py first')
        receipt = json.loads(report.read_text(encoding='utf8'))
        part.check(receipt['original'] == part.V92 and receipt['study'] == part.digest(source)
                   and receipt['build'] == part.digest(HERE/'sill_ends.py'), 'study identity')
    else:
        part.check(part.digest(source) == part.V92, source)
    part.check(int(width) == 1512 and int(samples) == 32 and jobs, 'matched study size')
    study = flank_views.parent.v85.prior.study
    study.setup(render)
    render.DETAIL.update(flank_views.DETAIL)
    render.DETAIL['elbowR'] = ((3.250,-.147,2.346),(3.326,-.252,2.310),.131,1.37)
    windows = {}
    for side in 'LR':
        for prefix, h, left in (('elbow',1104,700),('post',1057,155)):
            view = prefix + side
            x = left if side == 'L' else 1512 - left - 600
            windows[view] = (x, 0, 600, 356, h)
    render.JOBS = study.JOBS = tuple(v + '.day' for v in windows)
    part.check(all(not (dest/(key+ext)).is_symlink() for key in jobs
                   for ext in ('.png','.json')), 'unexpected linked output')
    old = render.camera
    def camera(view):
        r = scene.render
        x, y, w, h, full = windows[view]
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x = (x+.1)/1512, (x+w+.1)/1512
        r.border_min_y, r.border_max_y = (full-y-h+.1)/full, 1.
        return old(view)
    render.camera = camera
    study.capture(render)
    for job in jobs:
        p = dest / (job+'.json')
        data = json.loads(p.read_text(encoding='utf8'))
        x, y, w, h, full = windows[job.split('.')[0]]
        part.check(data['settings']['size'] == [1512, full], 'frame')
        data.update(window=[x, y, w, h], capture=part.digest(Path(__file__)))
        p.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__ == '__main__':
    shoot()
