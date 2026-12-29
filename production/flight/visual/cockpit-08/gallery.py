"""Pack matched local renders and check the portable C08 review. No running Blender needed."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re

from PIL import Image
import seated_angles

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REVIEW = ROOT / 'production/evidence/cockpit-08'
ASSET = ROOT / 'production/art/Tejas-Mk1/Tejas-Mk1-V81.blend'
GAME = REVIEW.parent / 'dcs-v80-phase7-r3/cockpit'
SHOTS = {'lap': '05-stick', 'left': '02-left', 'right': '03-right',
         'pilot': '01-forward', 'instruments': '04-instruments'}
SIDES = ('before', 'after')


def require(ok, reason):
    if not ok:
        raise ValueError(str(reason))


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def fingerprint(settings):
    return hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()


def flight():
    script = HERE / 'render.py'
    jobs, = (ast.literal_eval(line.value) for line in ast.parse(script.read_text(encoding='utf-8')).body
             if isinstance(line, ast.Assign) and getattr(line.targets[0], 'id', '') == 'JOBS')
    seated_angles.parameters()
    jobs += tuple(name + '.day' for name in seated_angles.ANGLES)
    page = (REVIEW / 'review.html').read_text(encoding='utf-8')
    listing = re.search(r'const jobs = (\[.*?\]);', page, re.S)
    require(listing and json.loads(listing.group(1)) == list(jobs) and
            len(set(jobs)) == len(jobs), 'Viewer and render list differ')
    manifest = json.loads((REVIEW / 'manifest.json').read_text())
    hashes = {'before': manifest['phase7'], 'after': manifest['aircraft_sha256']}
    require(sha(ASSET) == hashes['after'], 'V81 release differs from manifest')
    originals = {}
    for view, photo in SHOTS.items():
        path = GAME / (photo + '.jpg')
        require(f'{view}:"{photo}"' in page, view)
        with Image.open(path) as im:
            require(im.size == (3440, 1440), path)
            im.verify()
        originals[view] = dict(file=path.name, sha256=sha(path))
    return jobs, dict(aircraft=hashes, render=sha(script), r3=originals,
                      angles=sha(seated_angles.SCRIPT), views=sha(seated_angles.VIEWS))


def source(path, job, header, side):
    photo = path / side / (job + '.png')
    rec = json.loads(photo.with_suffix('.json').read_text())
    s = rec['settings']
    require(rec['aircraft'] == header['aircraft'][side] and rec['script'] == header['render']
            and s['view'] == job and rec['matched'] == fingerprint(s)
            and rec['image'] == sha(photo) and rec['seconds'] > 0, photo)
    if job.split('.')[0] in seated_angles.ANGLES:
        check_eye(s)
    return rec


def check_eye(s):
    """Check the camera's actual world matrix, not just the requested orientation."""
    from math import atan, atan2, degrees, hypot
    key = s['view'].split('.')[0]
    pose = s['pose']
    eye = tuple(row[3] for row in pose[:3])
    x, y, z = (-row[2] for row in pose[:3])
    angles = degrees(atan2(y,x)), degrees(atan2(z,hypot(x,y))), degrees(2*atan(18/s['lens']))
    ref = seated_angles.parameters()[0]
    require(max(abs(a-b) for a,b in zip(eye,(ref[0],0.,ref[1]+.70))) < 1e-5, key+' eye')
    require(max(abs(a-b) for a,b in zip(angles,seated_angles.ANGLES[key])) < .001, key+' lens/angle')


def preview(src, dst, size):
    # Reuse an identical conversion across partial passes. Keep the cache with local PNGs.
    key = src.with_suffix('.preview.json')
    if dst.is_file() and key.is_file():
        pair = json.loads(key.read_text())
        if pair == [sha(src), sha(dst)]:
            return pair[1]
    with Image.open(src) as im:
        require(im.size == tuple(size) and im.mode == 'RGB', src)
        data = im.convert('RGB')
        data.info.clear()
        data.save(dst, 'WEBP', quality=96, method=5)
    digest = sha(dst)
    key.write_text(json.dumps([sha(src), digest]) + '\n')
    return digest


def plate(src, out, asset=ASSET):
    """Use the H01 projection so all six browser overlays still land on the glass."""
    folder = out / 'studio'
    dest = folder / 'pilot.off.webp'
    index = folder / 'pilot.off.json'
    recipe = REVIEW.parent / 'hardware-h01/study.json'
    original = json.loads(recipe.read_text(encoding='utf-8'))['capture_recipes']['pilot/day']
    info = json.loads((src.with_suffix('.json') if src else index).read_text(encoding='utf-8'))
    require(info['source'] == sha(asset) and info['style'] == 'off' and info['view'] == 'pilot',
            'Wrong browser image')
    expected = dict(original, samples=info['recipe']['samples'])
    require(info['recipe'] == expected and expected['size'] == [1552, 873], 'Wrong browser camera')
    if src:
        require(sha(src) == info['sha256'], src)
        folder.mkdir(parents=True, exist_ok=True)
        info['webp'] = preview(src, dest, expected['size'])
        index.write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
    with Image.open(dest) as im:
        require(im.size == tuple(expected['size']) and sha(dest) == info['webp'], dest)
        im.load()
    print('PASS', asset.stem, 'Studio screen background at H01 projection')


def studio(src, out):
    folder = out / 'studio'
    index = folder / 'workbench.json'
    receipt = json.loads(((src/'studio.json') if src else index).read_text(encoding='utf-8'))
    manifest = json.loads((REVIEW/'manifest.json').read_text(encoding='utf-8'))
    require(receipt['source'] == manifest['aircraft_sha256'] and receipt['frame'] == 241
            and receipt['script'] == sha(HERE/'workbench.py')
            and receipt['viewport'] == sha(HERE.parents[1]/'studio/viewport.py'), 'Studio source')
    require(set(receipt['frames']) == set(manifest['studio']['framing']['first_hits']), 'Studio views')
    if src:
        folder.mkdir(parents=True, exist_ok=True)
    for key, info in receipt['frames'].items():
        stem = key.lower().replace(' ','-')
        target = folder/(stem+'.webp')
        if src:
            raw = src/(stem+'.png')
            require(sha(raw) == info['png'], raw)
            info['webp'] = preview(raw, target, [1600,900])
        require(sha(target) == info['webp'], target)
    if src:
        index.write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print('PASS all seven cold Studio views plus full lever travel')


def pack(path, out, partial):
    jobs, header = flight()
    frames = out / 'frames'
    frames.mkdir(parents=True, exist_ok=True)
    pairs = {}
    count = 0
    for job in jobs:
        pair = {}
        for side in SIDES:
            src = path / side / (job + '.png')
            if partial and not src.with_suffix('.json').is_file():
                continue
            rec = source(path, job, header, side)
            require(pair.setdefault('settings', rec['settings']) == rec['settings'],
                    f'Mismatched settings for {job}')
            name = f'{job}.{side}.webp'
            digest = preview(src, frames / name, rec['settings']['size'])
            pair[side] = dict(png=rec['image'], webp=digest, seconds=rec['seconds'])
            count += 1
        if all(key in pair for key in SIDES):
            pair['matched'] = fingerprint(pair['settings'])
            pairs[job] = pair
    print(f'{count} captures, {len(pairs)} matched pairs')
    if not partial:
        (out / 'captures.json').write_text(json.dumps(dict(header, pairs=pairs), indent=2) + '\n')
        check(out)


def check(out):
    jobs, header = flight()
    plate(None, out)
    studio(None, out)
    index = json.loads((out / 'captures.json').read_text())
    pairs = index.pop('pairs')
    require(index == header and tuple(pairs) == jobs, 'Wrong assets, script, camera set or R3 captures')
    expected = set()
    elapsed = 0
    for job in jobs:
        pair = pairs[job]
        settings = pair['settings']
        require(settings['view'] == job and fingerprint(settings) == pair['matched'], job)
        if job.split('.')[0] in SHOTS and job.endswith('.day'):
            require(settings['size'] == [3440, 1440], job)
        if job.split('.')[0] in seated_angles.ANGLES:
            check_eye(settings)
        for side in SIDES:
            name = f'{job}.{side}.webp'
            path = out / 'frames' / name
            expected.add(name)
            data = pair[side]
            require(sha(path) == data['webp'] and re.fullmatch('[0-9a-f]{64}', data['png'])
                    and data['seconds'] > 0, path)
            with Image.open(path) as im:
                require(im.format == 'WEBP' and im.size == tuple(settings['size']), path)
                im.load()
            elapsed += data['seconds']
    require({p.name for p in (out / 'frames').glob('*.webp')} == expected, 'Extra frames')
    print(f'PASS {len(expected)} WebP views, {len(SHOTS)} Windows shots, '
          f'{elapsed:.1f} s captured in Blender')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    source_mode = cli.add_mutually_exclusive_group()
    source_mode.add_argument('--renders', type=Path, help='Directory with before and after subfolders')
    source_mode.add_argument('--plate', type=Path, help='New pilot.off.png with a neighbouring photo.py receipt')
    source_mode.add_argument('--studio', type=Path, help='Capture directory created by workbench.py')
    cli.add_argument('--output', type=Path, default=REVIEW)
    cli.add_argument('--partial', action='store_true', help='Pack finished images only, leave the index alone')
    args = cli.parse_args()
    folder = args.output.resolve()
    scratch = ROOT / '.research'
    require(folder == REVIEW or folder.is_relative_to(scratch), folder)
    if args.studio:
        require(args.studio.resolve().is_relative_to(scratch) and not args.partial, args.studio)
        studio(args.studio.resolve(), folder)
    elif args.plate:
        require(args.plate.resolve().is_relative_to(scratch) and not args.partial, args.plate)
        plate(args.plate.resolve(), folder)
    elif args.renders is None:
        require(not args.partial, 'A partial pass needs --renders')
        check(folder)
    else:
        require(args.renders.resolve().is_relative_to(scratch), args.renders)
        pack(args.renders.resolve(), folder, args.partial)
