"""Publish or recheck matched C31 captures in the current project only."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import struct

from sill_ends import NAME, V92, check, digest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / 'production/evidence/cockpit-31'
FRAMES = ('elbowL', 'elbowR', 'postL', 'postR', 'endL', 'endR')
SIDES = ('before', 'after')


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def validate(files, proof, motion):
    check(proof['original'] == V92 and proof['study'] == motion['aircraft_sha256'], 'source')
    check(proof['script'] == digest(HERE/'check_ends.py') and
          proof['build'] == digest(HERE/'sill_ends.py'), 'receipt scripts')
    check(proof['sweep']['poses'] == 248 and proof['sweep']['overlaps'] == 0, 'sweep')
    prior = OUT.parent/'cockpit-29'
    base = read(prior/'motion.json')
    check(motion == dict(base, aircraft_sha256=proof['study'], addedObjects=[NAME]),
          'inherited motion')
    poses = read(OUT.parent/'cockpit-19/captures.json')['pairs']
    check(set(files) == set(FRAMES), 'six angles')
    for view in FRAMES:
        pair = files[view]
        raised = view.startswith('end')
        if not raised:
            check(proof['before'][view]['clear'] > 0 and
                  proof['after'][view].get('clear', 0) == 0, view)
        check(set(pair) == set(SIDES), view)
        for side, data in pair.items():
            cfg = data['settings']
            check(data['aircraft'] == (V92 if side == 'before' else proof['study']), view)
            check(cfg['view'] == view+'.day' and cfg['device'] == 'CPU' and
                  cfg['frame'] == (73 if raised else 1) and
                  cfg['samples'] == (40 if raised else 32), view)
            check(data['matched'] == sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest(),
                  'capture fingerprint')
            check(data['capture'] == digest(HERE/('open_ends.py' if raised else 'windows.py')) and
                  data['script'] == digest(HERE.parent/'cockpit-08/render.py') and
                  data['study'] == digest(HERE.parent/'cockpit-09/study.py'), view)
            if view in ('postL', 'postR', 'elbowL'):
                check(cfg == poses[view+'.day']['settings'], view+' C19 lens or lighting')
            if raised:
                check('window' not in data and cfg['size'] == [1160,753], 'raised')
            else:
                x = dict(elbowL=700, elbowR=212, postL=155, postR=757)[view]
                check(data['window'] == [x,0,600,356], 'window')
        for key in ('settings', 'matched', 'moving', 'input'):
            check(pair['before'][key] == pair['after'][key], (view,key))


def check_saved(proof):
    """Validate the promoted aircraft, receipt, and its untouched frame-one camera."""
    master = ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V93.blend'
    record = read(OUT/'manifest.json')
    check(master.resolve() == master and digest(master) == record['aircraft_sha256']
          == proof['study'] and record['v92'] == V92, 'published source')
    check(record['sweep'] == digest(OUT/'sweep.json') and
          record['motion'] == digest(OUT/'motion.json'), 'published checks')
    older = read(OUT.parent/'cockpit-29/open.json')
    now = read(OUT/'open.json')
    check(older['aircraft'] == V92 and now['camera'] == record['camera']
          and now['size'] == [1920,1080] and now['frame'] == 1, 'saved view')
    check(now == dict(older, aircraft=proof['study'], image=digest(OUT/'open.png')),
          'camera, lighting or output change')
    with (OUT/'open.png').open('rb') as f:
        header = f.read(24)
    check(header[:8] == b'\x89PNG\r\n\x1a\n' and
          list(struct.unpack('>II', header[16:24])) == now['size'], 'saved image')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--renders', type=Path, help='Read the original local captures and publish once')
    folder = cli.parse_args().renders
    if folder:
        folder = folder.absolute()
        check(folder.resolve() == folder and folder.is_relative_to(ROOT/'.research'), folder)
        proof, motion = (read(folder/f) for f in ('sweep.json', 'motion.json'))
        check(digest(folder/'Tejas-Mk1-V92-sill.blend') == proof['study'], 'trial')
        jobs = {v:{k:folder/(k+'Up' if v.startswith('end') else k)/(v+'.day.png')
                   for k in SIDES} for v in FRAMES}
        files = {v:{k:read(p.with_suffix('.json')) for k,p in pair.items()} for v,pair in jobs.items()}
    else:
        proof, motion, files = (read(OUT/f) for f in ('sweep.json','motion.json','captures.json'))
    validate(files, proof, motion)
    if not folder:
        check_saved(proof)
    output = {}
    for v, pair in files.items():
        for k, record in pair.items():
            target = OUT/(k+'-'+v+'.png')
            source = jobs[v][k] if folder else target
            check(source.resolve() == source and digest(source) == record['image'], source)
            data = source.read_bytes()
            size = record['window'][2:] if 'window' in record else record['settings']['size']
            check(data[:8] == b'\x89PNG\r\n\x1a\n' and list(struct.unpack('>II', data[16:24])) == size, source)
            output[target] = data
    if folder:
        for key, record in (('motion',motion), ('sweep',proof), ('captures',files)):
            output[OUT/(key+'.json')] = (json.dumps(record,indent=2,sort_keys=True,
                                                    allow_nan=False)+'\n').encode()
        check(OUT.resolve() == OUT and all(not p.is_symlink() and
              (not p.exists() or p.read_bytes() == data) for p,data in output.items()), 'preserve prior evidence')
        OUT.mkdir(exist_ok=True)
        for p, data in output.items():
            if not p.exists():
                with p.open('xb') as f:
                    f.write(data)
    print('Checked six matched views, two sill ends and the inherited motion record')


if __name__ == '__main__':
    main()
