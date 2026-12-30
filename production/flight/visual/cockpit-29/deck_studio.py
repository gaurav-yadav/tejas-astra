"""Capture or verify the cold V92 Workbench views from a separate Blender process."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
FLIGHT = HERE.parents[1]
ROOT = FLIGHT.parents[1]
REVIEW = ROOT/'production/evidence/cockpit-29'
MODEL = ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V92.blend'
C08 = HERE.parent/'cockpit-08'
STUDIO = FLIGHT/'studio'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def capture():
    import bpy
    sys.path[:0] = [str(STUDIO),str(FLIGHT/'live3d'),str(C08)]
    import deck92_views
    import workbench
    deck92_views.register(bpy.context)
    dest = Path(os.environ['C29_CAPTURE']).resolve()
    if not dest.is_relative_to(ROOT/'.research') or any(dest.iterdir()):
        raise ValueError('Choose an empty local review folder')
    workbench.capture(dest)
    path = dest/'studio.json'
    info = json.loads(path.read_text(encoding='utf8'))
    info.update(angles=sha(STUDIO/'seat_views.py'),cabin=sha(STUDIO/'cabin_views.py'),
                station=sha(STUDIO/'station_views.py'),detail=sha(STUDIO/'detail85_views.py'),
                edge=sha(STUDIO/'edge86_views.py'),flank=sha(STUDIO/'flank87_views.py'),webbing=sha(STUDIO/'web88_views.py'),relief=sha(STUDIO/'relief89_views.py'),arch=sha(STUDIO/'arch90_views.py'),sight=sha(STUDIO/'sight91_views.py'),deck=sha(STUDIO/'deck92_views.py'),wrapper=sha(Path(__file__)))
    path.write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')


def check(raw):
    sys.path.insert(0,str(C08))
    from gallery import preview,require
    from PIL import Image
    folder = REVIEW/'studio'
    index = folder/'workbench.json'
    data = json.loads((raw/'studio.json' if raw else index).read_text(encoding='utf8'))
    parent = json.loads((REVIEW.parent/'cockpit-27/studio/workbench.json').read_text(encoding='utf8'))
    master = json.loads((REVIEW/'manifest.json').read_text(encoding='utf8'))
    require(data['source']==master['aircraft_sha256']==sha(MODEL) and data['frame']==241,
            'Wrong V92 session')
    require(data['angles']==sha(STUDIO/'seat_views.py') and data['cabin']==sha(STUDIO/'cabin_views.py') and
            data['station']==sha(STUDIO/'station_views.py') and data['detail']==sha(STUDIO/'detail85_views.py') and
            data['edge']==sha(STUDIO/'edge86_views.py') and data['flank']==sha(STUDIO/'flank87_views.py') and
            data['webbing']==sha(STUDIO/'web88_views.py') and
            data['relief']==sha(STUDIO/'relief89_views.py') and
            data['arch']==sha(STUDIO/'arch90_views.py') and
            data['sight']==sha(STUDIO/'sight91_views.py') and
            data['deck']==sha(STUDIO/'deck92_views.py') and
            data['wrapper']==sha(Path(__file__)) and
            data['script']==sha(C08/'workbench.py') and data['viewport']==sha(STUDIO/'viewport.py'),
            'Studio camera source changed')
    added = {'Key clearance','Left end','Front inserts','Rear inserts'}
    require(set(data['frames'])==set(parent['frames'])|added,'Incomplete view set')
    eyes = set()
    if raw:
        folder.mkdir(parents=True,exist_ok=True)
    for view,f in data['frames'].items():
        label = view.lower().replace(' ','-')
        require(f['image']==label+'.png' and f['throttle']==int(view=='Throttle slot full'),view)
        if view in parent['frames']:
            require(all(f[k]==parent['frames'][view][k] for k in ('eye','clip','lens','view')),view)
        require(0<f['clip']<.002 and (8 if view=='Vacant seat' else 12)<f['lens']<42,view)
        eyes.add(tuple(f['eye']))
        dest = folder/(label+'.webp')
        if raw:
            path = raw/f['image']
            require(sha(path)==f['png'],path)
            f['webp'] = preview(path,dest,[1600,900])
        require(sha(dest)==f['webp'],view)
        with Image.open(dest) as im:
            require(im.format=='WEBP' and im.size==(1600,900),view)
            im.load()
    require(len(eyes)==len(data['frames'])-1,'Duplicate eyes')
    if raw:
        index.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print('PASS V92 Workbench',len(eyes),'camera positions and the full-throttle comparison')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',type=Path,help='Fresh folder under .research')
    parser.add_argument('--blender',default=os.environ.get('TEJAS_BLENDER',
                        '/Applications/Blender.app/Contents/MacOS/Blender'))
    args = parser.parse_args()
    if not args.capture:
        check(None)
        return
    baseline = json.loads((REVIEW/'manifest.json').read_text(encoding='utf8'))
    dest = args.capture.absolute()
    base = ROOT/'.research/phase5'
    if (dest.resolve()!=dest or not dest.is_relative_to(ROOT/'.research') or dest.exists() or dest.is_symlink()
            or sha(MODEL)!=baseline['aircraft_sha256'] or base.resolve()!=base):
        raise ValueError('Check V92 and choose a fresh local capture directory')
    base.mkdir(parents=True,exist_ok=True)
    dest.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix='session-',dir=base) as session:
        src = Path(session)/'V92-live.blend'
        shutil.copyfile(MODEL,src)
        subprocess.run([args.blender,'-b','--factory-startup','--disable-autoexec',src,'-t','3',
                        '--python-exit-code','1','-P',Path(__file__),'--',session,'--studio','--v92','--observe'],
                       cwd=ROOT,check=True,env={**os.environ,'C29_CAPTURE':str(dest)})
        if sha(MODEL)!=baseline['aircraft_sha256'] or sha(src)!=sha(MODEL):
            raise RuntimeError('Unexpected change to the preview input')
    check(dest)


if __name__=='__main__':
    if '--' in sys.argv and 'bpy' in sys.modules:
        capture()
    else:
        main()
