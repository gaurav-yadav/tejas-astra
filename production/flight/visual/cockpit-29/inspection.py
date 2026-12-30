"""Validate the V92 cockpit walk-through against the original comparisons."""
import argparse
import json
import re
from pathlib import Path

from PIL import Image

import deck_gallery as deck
from deck_gallery import OUT, POSE, c08, fingerprint, preview, read, require, sha

# Each reference is a particular side of a tracked comparison. The last key is
# the original capture rig for detail angles absent from the V91/V92 pair set.
SOURCES = (
    (17, 'after', '', 'lap.day pilot.day left.day right.day instruments.day lap.night '
     'portIdle.day portFull.day trackL.day stick.day stick.night limitDown.day seatGuide.day '
     'starboardBank.day starboardBank.night closeR.day lidL.day lidR.day glassL.day glassR.day'),
    (17, 'after', 'shared', 'closeL.day'),
    (19, 'before', 'flanks', 'braceL.day wallR.day'),
    (19, 'after', '', 'mid.day mouldHi.day'),
    (21, 'before', 'shared', 'feet.day feet.rake boot.day'),
    (21, 'before', 'views', 'frontToe.day frontOther.day'),
    (21, 'before', 'webbing', 'strap.day'),
    (23, 'before', 'relief', 'denseR.day lipRear.day'),
    (25, 'before', 'arch', 'angleR.day linerR.day raisedShelf.day'),
    (27, 'before', '', 'rimCheck.day'),
    (29, 'before', '', 'tips.day tips.night'),
)
RECORD = OUT/'inspection.json'
DETAILS = OUT/'inspection'


def match(job, original, other):
    for label, data in (('original', original), ('V92', other)):
        require(isinstance(data, dict) and all(k in data for k in POSE),
                job+' missing '+label+' capture data')
        settings = data['settings']
        require(isinstance(settings, dict) and settings.get('view') == job and
                fingerprint(settings) == data['matched'], job+' '+label+' fingerprint')
    require(all(original[k] == other[k] for k in POSE), job+' pose or lighting')


def supplement(job, rig, old, latest, data):
    """Keep the V92 side of the comparison independently of the earlier settings."""
    match(job, old['pairs'][job], data)
    require(data.get('aircraft') == latest['aircraft']['after'] and
            data.get('views') == old[rig] == latest[rig] and
            data.get('script') == old['render'] == latest['render'] and
            data.get('study') == old['study'] == latest['study'] and
            data.get('neutral', False) is False, job+' stale driver')
    proof = {k: data[k] for k in (*POSE, 'aircraft', 'views', 'script', 'study')}
    # Only the drivers that support a neutral-material pass set this flag.
    if 'neutral' in data:
        proof['neutral'] = data['neutral']
    return proof


def check_page(page, plates):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), 'Duplicate inspection key')
        return obj

    def constant(name):
        starts = list(re.finditer(r'^[ \t]*const\s+'+name+r'\s*=\s*', page, re.M))
        require(len(starts) == 1, 'Expected one inspection index for '+name)
        value, end = json.JSONDecoder(object_pairs_hook=unique).raw_decode(page, starts[0].end())
        require(page[end:].lstrip().startswith(';'), 'Invalid inspection index for '+name)
        return value

    require(len(plates) == 39 and constant('plates') == plates, 'Image links or version labels')
    groups = constant('groups')
    require(isinstance(groups, list), 'Inspection groups')
    keys = []
    for group in groups:
        require(isinstance(group, list) and len(group) == 2 and
                isinstance(group[0], str) and group[0].strip() and
                isinstance(group[1], list) and group[1] and
                all(isinstance(key, str) for key in group[1]), 'Malformed inspection group')
        keys.extend(group[1])
    require(len(keys) == len(plates) and set(keys) == plates.keys(), 'Inspection group coverage')
    captions = constant('captions')
    require(isinstance(captions, dict) and captions.keys() == plates.keys(), 'Caption coverage')
    for job, pair in captions.items():
        require(isinstance(pair, list) and len(pair) == 2 and
                all(isinstance(text, str) and text.strip() for text in pair), job+' caption')


def photo(path, record, size):
    require(path.is_file() and not path.is_symlink() and sha(path) == record['webp'] and
            re.fullmatch('[0-9a-f]{64}', record['png']) and record['seconds'] > 0, path)
    with Image.open(path) as im:
        require(im.format == 'WEBP' and im.size == tuple(size), path)
        im.load()
        require(max(hi for _, hi in im.getextrema()) > 10, path)


def receipt(folder=None):
    galleries = {}
    headers = {}
    for n in range(17,30,2):
        local = OUT.parent/f'cockpit-{n}'
        path = local/'captures.json'
        book = galleries[n] = read(path)
        require(book['aircraft']['after'] == read(local/'manifest.json')['aircraft_sha256'], local)
        if n > 17:
            require(book['prior_captures'] == headers[str(n-2)] and
                    book['aircraft']['before'] == galleries[n-2]['aircraft']['after'], path)
        headers[str(n)] = sha(path)
    latest = galleries[29]
    require(latest['aircraft']['after'] == sha(deck.MODEL), 'V92 aircraft')
    if folder:
        folder = folder.resolve()
        require(folder.is_relative_to(deck.spec.ROOT/'.research'), 'Local copies only')
        DETAILS.mkdir(exist_ok=True)
    saved = {} if folder else read(RECORD)['pairs']
    jobs, plates, converted = {}, {}, set()
    for n, side, rig, names in SOURCES:
        old = galleries[n]
        revision = 86+(n-17)//2-int(side=='before')
        for job in names.split():
            require(job not in jobs, job)
            earlier = old['pairs'][job]
            size = earlier['settings']['size']
            prefix = '' if n==29 else f'../cockpit-{n}/'
            left = prefix+'frames/'+job+'.'+side+'.webp'
            photo(OUT/left, earlier[side], size)
            if rig:
                right = 'inspection/'+job+'.webp'
                converted.add(OUT/right)
                require(job not in latest['pairs'], job+' rig')
                raw = (c08.source(folder, job, latest, 'after') if folder
                       else saved.get(job, {}).get('supplement'))
                proof = supplement(job, rig, old, latest, raw)
                if folder:
                    image = preview(folder/'after'/(job+'.png'), OUT/right, size)
                    record = dict(png=raw['image'], webp=image, seconds=raw['seconds'])
                else:
                    record = saved[job]['after']
            else:
                right = 'frames/'+job+'.after.webp'
                newer = latest['pairs'][job]
                match(job, earlier, newer)
                record = newer['after']
            photo(OUT/right, record, size)
            plates[job] = [revision, left, right]
            jobs[job] = dict(reference=revision, source=old['aircraft'][side],
                             capture=earlier['matched'], original=earlier[side],
                             after=record, rig=rig or 'deck comparison')
            if rig:
                jobs[job]['supplement'] = proof
    require(len(jobs)==39 and len(converted)==14 and
            converted==set(DETAILS.glob('*.webp')), 'Inspection coverage')
    check_page((OUT/'inspection.html').read_text(encoding='utf8'), plates)
    return dict(aircraft=latest['aircraft']['after'], galleries=headers, pairs=jobs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--renders', type=Path, help='Publish additional V92 angles from a local render folder')
    args = parser.parse_args()
    if args.renders:
        result = receipt(args.renders)
        RECORD.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf8')
    require(receipt() == read(RECORD), 'Stale cockpit overview')
    print('PASS V92 cockpit overview, 39 matched pairs, 14 additional V92 images')
