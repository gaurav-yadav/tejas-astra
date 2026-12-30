"""Verify V93 Studio against the saved V92 camera poses and two new sill views."""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
F = HERE.parents[1]
ROOT = HERE.parents[3]
PROOF = ROOT/'production/evidence/cockpit-31'
MODEL = ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V93.blend'
C08 = HERE.parent/'cockpit-08'
sys.path[:0] = [str(HERE), str(C08), str(F/'studio'), str(F/'live3d')]
from sill_ends import check, digest


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def framing(raw=None):
    from PIL import Image
    from gallery import plate, preview
    source = digest(MODEL)
    target = PROOF/'studio'
    record = target/'workbench.json'
    data = read(raw/'studio.json' if raw else record)
    parent = read(PROOF.parent/'cockpit-29/studio/workbench.json')['frames']
    frames = data['frames']
    check(data['source'] == source == read(PROOF/'manifest.json')['aircraft_sha256'], 'V93')
    check(data['frame'] == 241 and data['script'] == digest(C08/'workbench.py') and
          data['viewport'] == digest(F/'studio/viewport.py'), 'Workbench')
    check(set(frames) == set(parent) | {'Left sill end', 'Right sill end'}, 'angles')
    files = [HERE/'sill_studio.py', F/'studio/sill93_views.py', F/'studio/deck92_views.py']
    wrappers = {p.name:digest(p) for p in files}
    if raw:
        data['wrappers'] = wrappers
    check(data['wrappers'] == wrappers, 'capture source')
    eyes = set()
    for name, item in frames.items():
        key = name.lower().replace(' ', '-')
        check(item['image'] == key+'.png' and item['throttle'] == int(name=='Throttle slot full'), name)
        if name in parent:
            check(all(item[k] == parent[name][k] for k in ('eye','view','clip','lens','throttle')), name)
        else:
            check(item['view'] == name and 0 < item['clip'] < .002 and 12 < item['lens'] < 42, name)
        eyes.add(tuple(item['eye']))
        dest = target/(key+'.webp')
        if raw:
            path = raw/item['image']
            check(digest(path) == item['png'], path)
            item['webp'] = preview(path, dest, [1600,900])
        check(digest(dest) == item['webp'], dest)
        with Image.open(dest) as im:
            check(im.size == (1600,900) and im.format == 'WEBP', dest)
            im.load()
    check(len(eyes) == len(frames)-1 == 53, 'camera count')
    if raw:
        record.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    plate(None, PROOF, MODEL)
    print('PASS V93 Workbench, 53 positions including both ends and one extra grip pose')


def run():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--capture', type=Path, help='New directory in .research for a fresh comparison')
    cli.add_argument('--blender', default='/Applications/Blender.app/Contents/MacOS/Blender')
    args = cli.parse_args()
    if not args.capture:
        return framing()
    out = args.capture.absolute()
    base = ROOT/'.research/phase5'
    check(out.resolve()==out and out.is_relative_to(ROOT/'.research') and
          base.resolve()==base and not out.exists() and not out.is_symlink(), 'new directory')
    sig = read(PROOF/'manifest.json')['aircraft_sha256']
    check(MODEL.resolve() == MODEL and digest(MODEL)==sig, 'V93 aircraft')
    out.mkdir(parents=True)
    base.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='session-',dir=base) as session:
        src = Path(session)/'V93-live.blend'
        shutil.copyfile(MODEL,src)
        subprocess.run([args.blender,'-b','--factory-startup','--disable-autoexec',src,'-t','3',
                        '--python-exit-code','1','-P',Path(__file__).resolve(),'--',session,
                        '--studio','--v93','--observe'], check=True, cwd=ROOT,
                       env={**os.environ,'C31_CAPTURE':str(out)})
        check(digest(MODEL) == digest(src) == sig, 'input changed')
    framing(out)


if __name__ == '__main__':
    if '--' in sys.argv and 'bpy' in sys.modules:
        import bpy
        import sill93_views
        import workbench
        dest = Path(os.environ['C31_CAPTURE']).resolve()
        check(dest.is_relative_to(ROOT/'.research') and not any(dest.iterdir()), 'capture path')
        sill93_views.register(bpy.context)
        workbench.capture(dest)
    else:
        run()
