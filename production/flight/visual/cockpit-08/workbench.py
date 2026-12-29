"""Capture Studio's cold, solid-texture views from a disposable V81 copy.

Run using the project Python. The inner Blender process calls the same camera
routine as the interactive preview. No window, browser, Lua or DCS is needed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SCRIPT = Path(__file__).resolve()
FLIGHT = SCRIPT.parents[2]
ROOT = SCRIPT.parents[4]
REVIEW = ROOT / 'production/evidence/cockpit-08'
MODEL = ROOT / 'production/art/Tejas-Mk1/Tejas-Mk1-V81.blend'
VIEWPORT = FLIGHT / 'studio/viewport.py'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def capture(out):
    import bpy
    sys.path[:0] = [str(FLIGHT / 'studio'),str(FLIGHT / 'live3d')]
    from rig import Rig
    from receiver import Receiver
    from viewport import Studio, C08
    assert bpy.app.background
    rig = Rig()
    seat = Studio(rig,Receiver(rig,rig.path.parent,True),[])
    scene = rig.scene
    for marker in scene.timeline_markers:
        marker.camera = None
    for obj in scene.objects:
        if obj.hide_get():
            obj.hide_render = True
    scene.camera = seat.camera
    r = scene.render
    r.resolution_percentage = 100
    r.use_compositing = r.use_sequencer = r.use_stamp = False
    r.image_settings.file_format,r.image_settings.color_mode,r.image_settings.color_depth = 'PNG','RGB','8'
    r.engine = 'BLENDER_WORKBENCH'
    sd = scene.display.shading
    sd.light,sd.studio_light,sd.color_type = 'STUDIO','paint.sl','TEXTURE'
    sd.background_type,sd.background_color = 'VIEWPORT',(.022,.038,.051)
    sd.show_cavity,sd.cavity_type,sd.show_specular_highlight = True,'WORLD',True
    scene.display.render_aa = '8'
    frames = {}
    for view in [*C08,'Throttle slot']:
        full = view in frames
        rig.state['throttle'] = float(full)
        seat.animate()
        seat.view = view
        seat.place_camera()
        bpy.context.view_layer.update()
        key = view + (' full' if full else '')
        target = out / (key.lower().replace(' ','-')+'.png')
        r.filepath = str(target)
        if bpy.ops.render.render(write_still=True) != {'FINISHED'}:
            raise RuntimeError(key)
        frames[key] = dict(view=view,png=sha(target),image=target.name,eye=list(seat.camera.location),
                           lens=seat.camera.data.lens,clip=seat.camera.data.clip_start,throttle=int(full))
    info = dict(source=sha(rig.path),blender=bpy.app.version_string,script=sha(SCRIPT),
                viewport=sha(VIEWPORT),frame=scene.frame_current,frames=frames)
    (out/'studio.json').write_text(json.dumps(info,indent=2)+'\n')


def main():
    from PIL import Image
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path,help='Fresh capture directory in .research')
    cli.add_argument('--blender',default=os.environ.get('TEJAS_BLENDER','/Applications/Blender.app/Contents/MacOS/Blender'))
    args = cli.parse_args()
    out = args.folder.resolve()
    if not out.is_relative_to(ROOT/'.research') or out.exists():
        raise ValueError('Choose an unused local path inside .research')
    out.mkdir(parents=True)
    base = ROOT/'.research/phase5'
    base.mkdir(exist_ok=True)
    manifest = json.loads((REVIEW/'manifest.json').read_text())
    if sha(MODEL) != manifest['aircraft_sha256'] or base.resolve() != base:
        raise ValueError('Check the aircraft and Studio directory')
    with tempfile.TemporaryDirectory(prefix='session-',dir=base) as folder:
        src = Path(folder)/'V81-live.blend'
        shutil.copyfile(MODEL,src)
        subprocess.run([args.blender,'-b','--factory-startup','--disable-autoexec',src,'-t','3',
                        '--python-exit-code','1','-P',SCRIPT,'--',folder,'--studio','--v81','--observe'],
                       cwd=ROOT,check=True,env={**os.environ,'C08_CAPTURE':str(out)})
        data = json.loads((out/'studio.json').read_text())
        assert sha(MODEL)==sha(src)==manifest['aircraft_sha256']==data['source']
    assert data['frame']==241 and set(data['frames'])==set(manifest['studio']['framing']['first_hits'])
    for rec in data['frames'].values():
        image = out/rec['image']
        assert rec['png']==sha(image)
        with Image.open(image) as im:
            assert im.size==(1600,900)
            im.load()
    print('PASS Studio stills',len(data['frames']))


if __name__=='__main__':
    if '--' in sys.argv and 'bpy' in sys.modules:
        capture(Path(os.environ['C08_CAPTURE']))
    else:
        main()
