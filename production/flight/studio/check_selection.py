"""Compare the Studio selection, Blender readback and actual Workbench framing."""
import argparse
import json
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
FLIGHT = HERE.parent
ROOT = FLIGHT.parents[1]
sys.path.insert(0, str(FLIGHT/'visual/cockpit-08'))
from gallery import preview, require, sha


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def verify(revision, run=None):
    evidence = ROOT/'production/evidence'
    folder = evidence/read(HERE/'aircraft.json')[revision]
    dest = folder/'studio'
    panel = read(dest/'pilot.off.json')
    wb = read(dest/'workbench.json')
    model = read(folder/'manifest.json')['aircraft_sha256']
    require(sha(ROOT/'production/art/Tejas-Mk1'/f'Tejas-Mk1-{revision}.blend') ==
            model == panel['source'] == wb['source'], 'Mismatched Studio sources')
    require(panel['style'] == 'off' and panel['view'] == 'pilot' and
            panel['webp'] == sha(dest/'pilot.off.webp'), 'Check the browser background')
    previous = read(evidence/'cockpit-08/studio/workbench.json')['frames']
    expected = set(wb['frames']).difference(previous)
    index = dest/'browser.json'
    if run:
        local = ROOT/'.research'/revision.lower()
        if run.resolve() != local/'qa' or not run.is_dir():
            raise ValueError('Expected the release test logs under .research')
        records = [json.loads(line.split('STUDIO ANGLE ',1)[1]) for line in
                   (run/'launcher.err').read_text().splitlines() if line.startswith('STUDIO ANGLE ')]
        report = json.loads((run/'launcher.out').read_text().split('\n',1)[1])
        require(report['source']==model and report['passed'] and report['background'],
                'Expected a completed isolated browser run')
    else:
        data = read(index)
        require(data['aircraft'] == model, index)
        records = data['selections']
    require(len(records) == len(expected) and {r['selected'] for r in records} == expected,
            'Incomplete selections')
    for r in records:
        view = r['selected']
        shot = wb['frames'][view]
        require(r['revision'] == revision and view == r['view'] and
                all(r[k] == shot[k] for k in ('eye','clip','lens','view')), view)
        name = view.lower().replace(' ','-')
        require(shot['webp'] == sha(dest/(name+'.webp')), view)
        pic = dest/('selected-'+name+'.webp')
        if run:
            src = local/'studio-ui'/(pic.stem+'.png')
            with Image.open(src) as im:
                require(im.width == 1400 and im.height >= 1080, view)
                size = im.size
            r.update(png=sha(src), webp=preview(src,pic,size), selection=pic.name)
        require(pic.name == r['selection'] and len(r['png'])==64 and sha(pic)==r['webp'], view)
        with Image.open(pic) as im:
            require(im.format=='WEBP' and im.width==1400 and im.height>=1080, view)
            im.load()
    if run:
        index.write_text(json.dumps(dict(aircraft=model,selections=records),indent=2)+'\n')
    print('PASS',revision,len(records),'camera selections, Blender replies and matching viewport poses')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('revision',choices=[key for key in read(HERE/'aircraft.json') if key!='V81'])
    cli.add_argument('--capture',type=Path,help='Local qa directory with launcher.err and launcher.out')
    args = cli.parse_args()
    verify(args.revision,args.capture)
