"""Render the three saved V94 inspection cameras in an isolated Blender session."""
from pathlib import Path
import sys
import json
from hashlib import sha256
import bpy

ROOT = Path(__file__).resolve().parents[4]
CAM = {'whole':'V94 • Wings', 'left':'V94 • Left wing', 'right':'V94 • Right wing',
       'eye':'Review • Eye'}


def main():
    src = Path(bpy.data.filepath)
    folder, width, samples, *shots = sys.argv[sys.argv.index('--')+1:]
    folder = Path(folder).absolute()
    for f in (src, folder):
        if not (f.resolve() == f and f.is_relative_to(ROOT/'.research')):
            raise ValueError('Use an isolated project-local copy')
    if not bpy.app.background or '--disable-autoexec' not in sys.argv or not shots:
        raise ValueError('Use background Blender, disabled scripts and named views')
    folder.mkdir(exist_ok=True)
    s = bpy.context.scene
    sha = sha256(src.read_bytes()).hexdigest()
    r = s.render
    r.engine = 'CYCLES'
    r.resolution_x, r.resolution_y = int(width), round(int(width)*9/16)
    r.resolution_percentage = 100
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGB'
    r.use_persistent_data = True
    r.use_motion_blur = r.use_stamp = False
    s.cycles.device = 'CPU'
    s.cycles.use_denoising = True
    s.cycles.samples = int(samples)
    s.cycles.seed = 41
    s.cycles.use_animated_seed = False
    for job in shots:
        name, sequence = job.split('@')
        s.camera = s.objects[CAM[name]]
        times = [int(q) for q in sequence.split('-')]
        for i in range(times[0], times[-1]+1):
            s.frame_set(i)
            f = folder/(name+'-'+str(i)+'.png')
            if f.exists() or f.is_symlink() or f.with_suffix('.json').exists():
                raise FileExistsError(f)
            r.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            proof = dict(shot=job, frame=i, camera=s.camera.name, source=sha, samples=int(samples),
                         pixels=[r.resolution_x, r.resolution_y], blender=bpy.app.version_string,
                         image=sha256(f.read_bytes()).hexdigest())
            f.with_suffix('.json').write_text(json.dumps(proof, indent=2)+'\n')
            print('CAPTURED', name, i, flush=True)
    if sha256(src.read_bytes()).hexdigest() != sha:
        raise RuntimeError('source changed')


if __name__ == '__main__':
    main()
