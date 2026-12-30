"""Verify ten display reference marks against each saved V92 seated camera.

Use an isolated V92 copy in background Blender. The R3 screen corners are the
inputs to the C08 framing estimate. They cannot verify the rest of the cockpit.
"""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
EVIDENCE = ROOT/'production/evidence/cockpit-29'
C08 = ROOT/'production/flight/visual/cockpit-08'


def require(ok, why):
    if not ok:
        raise ValueError(why)


def project(scene, captures):
    from mathutils import Matrix
    sys.path.insert(0, str(C08))
    import cameras

    scene.frame_set(1)
    corners = []
    for key in ('left', 'centre', 'right'):
        obj = scene.objects['SM_TJ_In_Display_' + key]
        quad = [obj.matrix_world @ vertex.co for vertex in obj.data.vertices]
        require(len(quad) == 4, key + ' display corners')
        quad.sort(key=lambda p: (-round(p.z, 5), -p.y))
        corners.extend(quad[:2 if key == 'centre' else 4])
    inverse = scene.objects['TJ • Root'].matrix_world.inverted()
    fit = cameras.check([list(inverse @ p) for p in corners])
    result = {}
    for view, measured in cameras.FACE_PIXELS.items():
        game = captures['r3'][view]
        photo = EVIDENCE.parent/'dcs-v80-phase7-r3/cockpit'/game['file']
        require(sha256(photo.read_bytes()).hexdigest() == game['sha256'], view + ' game image')
        shot = captures['pairs'][view + '.day']['settings']
        require(shot['frame'] == 1 and shot['size'] == [3440, 1440], view + ' framing')
        local = Matrix(shot['pose']).inverted()
        focal = shot['lens'] * 3440 / 36
        marks, errors = [], []
        for (x, y), point in zip(measured, corners, strict=True):
            p = local @ point
            require(p.z < 0, view + ' depth')
            u, v = 1720 - focal*p.x/p.z, 720 + focal*p.y/p.z
            require(0 < u < 3440 and 0 < v < 1440, view + ' bounds')
            marks.append([x, y, round(u, 2), round(v, 2)])
            errors.append(math.hypot(x-u, y-v))
        rms = math.sqrt(sum(x*x for x in errors) / len(errors))
        peak = max(errors)
        require(abs(fit[view]['rms_px'] - rms) < .01 and
                abs(fit[view]['max_px'] - peak) < .01, view + ' camera differs from C08')
        result[view] = dict(marks=marks, rms=round(rms, 1), peak=round(peak, 1))
    return result


def main():
    import bpy
    model = Path(bpy.data.filepath)
    require(bpy.app.background and model.is_relative_to(ROOT/'.research') and
            model.resolve() == model and not bpy.data.libraries, 'Use a local V92 copy')
    def read(name):
        return json.loads((EVIDENCE/name).read_text(encoding='utf8'))

    captures = read('captures.json')
    require(sha256(model.read_bytes()).hexdigest() == read('manifest.json')['aircraft_sha256']
            == captures['aircraft']['after'], 'Expected V92')
    scene = bpy.context.scene
    camera = scene.camera
    opening = read('open.json')
    require(opening['aircraft'] == captures['aircraft']['after'] and
            opening['image'] == sha256((EVIDENCE/'open.png').read_bytes()).hexdigest(),
            'Check saved camera image or aircraft')
    require(scene.frame_current == opening['frame'] == 1 and
            camera.name == opening['camera'] == 'Review • Eye' and
            [scene.render.resolution_x, scene.render.resolution_y] == opening['size'] and
            scene.render.resolution_percentage == 100 and scene.world.name == opening['world'] and
            camera.data.lens == opening['lens'] and scene.render.engine == opening['engine'] and
            scene.cycles.samples == opening['samples'] and
            all(abs(x-y) < 1e-6 for row, saved in zip(camera.matrix_world, opening['pose'], strict=True)
                for x, y in zip(row, saved, strict=True)), 'Check the saved pilot camera')
    data = project(scene, captures)
    page = (EVIDENCE/'review.html').read_text(encoding='utf8')
    key = 'const screenFit = '
    require(page.count(key) == 1, 'Expected one display overlay')
    saved, end = json.JSONDecoder().raw_decode(page.split(key)[1])
    require(saved == data and page.split(key)[1][end:].startswith(';'), 'Review screen fit')
    print('Verified saved pilot view, five R3 references and 50 V92 display marks')


if __name__ == '__main__':
    main()
