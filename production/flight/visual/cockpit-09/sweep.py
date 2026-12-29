"""Sample the actual V82 Studio gesture from two fixed inspection cameras.

Use the project Python with --capture and a new directory under .research.
The assembled frame pairs open directly from the local travel.html page.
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import preview
from preview import sha, MODEL, ROOT, REVIEW, STUDIO, FLIGHT, C08
import geometry
import context

SIDE = 'Stick travel'
HIGH = 'Overhead check'
ANGLES = {'side':SIDE,'high':HIGH}
PATHS = ('pitch','left','right')


def gesture(route,index):
    if route == 'pitch':
        return (index-4)*.25,0.
    return index/8., (-1. if route=='left' else 1.)*index/8.


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def scripts():
    return dict(sweep=sha(Path(__file__)),viewport=sha(STUDIO/'viewport.py'),
                views=sha(STUDIO/'seat_views.py'),context=sha(HERE/'context.py'))


def capture():
    import bpy
    from math import radians
    from mathutils import Matrix
    sys.path[:0] = [str(STUDIO),str(FLIGHT/'live3d')]
    from rig import Rig
    from receiver import Receiver
    from viewport import Studio, C08 as aircraft_views
    import seat_views
    dest = Path(os.environ['C09_MOTION']).resolve()
    check(bpy.app.background and dest.is_relative_to(ROOT/'.research') and not any(dest.iterdir()),
          'Empty local capture folder required')
    rig = Rig()
    seat_views.register(rig)
    aircraft_views[HIGH] = (*context.ACROSS[:2],21.5)
    deck = Studio(rig,Receiver(rig,rig.path.parent,True),[])
    scene = rig.scene
    for marker in scene.timeline_markers:
        marker.camera = None
    for obj in scene.objects:
        if obj.hide_get():
            obj.hide_render = True
    scene.camera = deck.camera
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
    bpy.context.view_layer.update()
    fixed = ('SM_TJ_Cushion',*('SM_TJ_In_'+n for n in ('PowerGrip','Boot','GripPlinth','PanLoop')))
    neutral = {name:scene.objects[name].matrix_world.copy() for name in (*fixed,*geometry.MOVING)}
    frames = {}
    cameras = {}
    pivot = Matrix.Translation((3.282,0,2.19))
    for tag,name in ANGLES.items():
        deck.view = name
        deck.place_camera()
        bpy.context.view_layer.update()
        matrix = deck.camera.matrix_world.copy()
        cameras[tag] = dict(view=name,eye=list(deck.camera.location),lens=deck.camera.data.lens,
                           clip=deck.camera.data.clip_start,pose=[list(row) for row in matrix])
        for route in PATHS:
            for i in range(9):
                pitch,roll = gesture(route,i)
                rig.state.update(pitch=pitch,roll=roll,throttle=0.)
                deck.animate()
                bpy.context.view_layer.update()
                key = f'{tag}-{route}-{i}'
                check(deck.camera.matrix_world==matrix,key+' camera changed')
                check(all(scene.objects[n].matrix_world==neutral[n] for n in fixed),key+' static part moved')
                turn = (pivot @ Matrix.Rotation(radians(13*roll),4,'X') @
                        Matrix.Rotation(radians(-11*pitch),4,'Y') @ pivot.inverted())
                recorded = {}
                for n in geometry.MOVING:
                    actual = scene.objects[n].matrix_world
                    target = turn @ neutral[n]
                    error = max(abs(x-y) for a,b in zip(actual,target) for x,y in zip(a,b))
                    check(error<2e-6,key+' pose differs '+n)
                    recorded[n] = [list(row) for row in actual]
                signature = hashlib.sha256(json.dumps(recorded,sort_keys=True).encode()).hexdigest()
                path = dest/(key+'.png')
                r.filepath = str(path)
                check(bpy.ops.render.render(write_still=True)=={'FINISHED'},key)
                frames[key] = dict(input=[pitch,roll],matrices=signature,png=sha(path))
    data = dict(aircraft=sha(rig.path),scripts=scripts(),cameras=cameras,frame=scene.frame_current,
                moving=geometry.MOVING,fixed=fixed,frames=frames,blender=bpy.app.version_string)
    (dest/'travel.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


def verify(raw=None):
    from gallery import preview as pack
    from PIL import Image
    dest = REVIEW/'travel'
    index = REVIEW/'travel.json'
    rec = json.loads((raw/'travel.json' if raw else index).read_text(encoding='utf8'))
    master = json.loads((REVIEW/'manifest.json').read_text(encoding='utf8'))
    check(rec['aircraft']==sha(MODEL)==master['aircraft_sha256'] and rec['frame']==241,'Wrong aircraft')
    check(rec['scripts']==scripts() and set(rec['moving'])==set(geometry.MOVING),'Motion sources')
    check(len(rec['frames'])==54 and rec['cameras']['side']['pose']!=rec['cameras']['high']['pose'],'Angles')
    if raw:
        dest.mkdir(exist_ok=True)
    poses = {}
    for route in PATHS:
        for i in range(9):
            control = gesture(route,i)
            for tag,name in ANGLES.items():
                check(rec['cameras'][tag]['view']==name,'Camera binding')
                key = f'{tag}-{route}-{i}'
                data = rec['frames'][key]
                check(tuple(data['input'])==control and
                      poses.setdefault(control,data['matrices'])==data['matrices'],key+' pose')
                dst = dest/(key+'.webp')
                if raw:
                    src = raw/(key+'.png')
                    check(sha(src)==data['png'],key+' PNG')
                    data['webp'] = pack(src,dst,[1600,900])
                check(sha(dst)==data['webp'],key+' preview')
                with Image.open(dst) as im:
                    check(im.size==(1600,900) and im.format=='WEBP',key+' size')
                    im.load()
    check(len(set(poses.values()))==25,'Unexpectedly repeated gesture')
    if raw:
        index.write_text(json.dumps(rec,indent=2)+'\n',encoding='utf8')
    print('PASS V82 travel, two inspection angles and 25 distinct five-part poses')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',type=Path)
    parser.add_argument('--blender',default=os.environ.get('TEJAS_BLENDER',
                        '/Applications/Blender.app/Contents/MacOS/Blender'))
    args = parser.parse_args()
    if not args.capture:
        verify()
        return
    dest = args.capture.absolute()
    base = ROOT/'.research/phase5'
    master = json.loads((REVIEW/'manifest.json').read_text(encoding='utf8'))
    check(dest==dest.resolve() and dest.is_relative_to(ROOT/'.research') and not dest.exists()
          and base.resolve()==base and sha(MODEL)==master['aircraft_sha256'],'Wrong source or target')
    base.mkdir(parents=True,exist_ok=True)
    dest.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix='session-',dir=base) as session:
        src = Path(session)/'V82-live.blend'
        shutil.copyfile(MODEL,src)
        subprocess.run([args.blender,'-b','--factory-startup','--disable-autoexec',src,'-t','2',
                        '--python-exit-code','1','-P',Path(__file__),'--',session,'--studio','--v82','--observe'],
                       cwd=ROOT,check=True,env={**os.environ,'C09_MOTION':str(dest)})
        check(sha(MODEL)==sha(src)==master['aircraft_sha256'],'The V82 source changed')
    verify(dest)


if __name__=='__main__':
    if '--' in sys.argv and 'bpy' in sys.modules:
        capture()
    else:
        main()
