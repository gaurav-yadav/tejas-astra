"""C31 · Check the low ends from above with the canopy raised."""
from pathlib import Path
import sys
import json
import bpy

ROOT = Path.cwd().resolve()
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(ROOT/'production/flight/visual/cockpit-19')]
import sill_ends as part
import flank_views
import render

def shoot():
    source = Path(bpy.data.filepath)
    out, width, samples, *jobs = sys.argv[sys.argv.index('--')+1:]
    dest = Path(out).absolute()
    scene = bpy.context.scene
    part.check(bpy.app.background and '--disable-autoexec' in sys.argv and not bpy.data.libraries,
               'background')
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
    roots = flank_views.parent.v85.prior.study
    roots.setup(render)
    for side, k in (('L', 1), ('R', -1)):
        v = 'end'+side
        eye = (3.326, .321*k, 2.630)
        target = (3.482, .389*k, 2.352)
        render.DETAIL[v] = eye, target, .152, 1.54
        render.EXTERIOR[v] = (73, target, tuple(x-y for x, y in zip(eye,target)))
    render.JOBS = roots.JOBS = ('endL.day','endR.day')
    part.check(jobs and set(jobs) <= set(render.JOBS) and
               all(not (dest/(key+ext)).is_symlink() for key in jobs
                   for ext in ('.png','.json')), 'fresh inspection jobs')
    roots.capture(render)
    for job in jobs:
        p = dest / (job+'.json')
        data = json.loads(p.read_text(encoding='utf8'))
        part.check(data['settings']['frame'] == 73, 'canopy open')
        data.update(capture=part.digest(Path(__file__)))
        p.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__ == '__main__':
    shoot()
