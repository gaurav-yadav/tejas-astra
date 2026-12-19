"""Two inspection cameras for the visible arc in an early, rear-facing film.
Run from the project root separately on r04 and the saved finish study. No scene save.
"""
import bpy, math, json, hashlib
from pathlib import Path
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view

root = Path.cwd()
out = root / 'production/evidence/mac-visual-r01'
folder = out / 'detail/early'
record = json.loads((out/'study.json').read_text())
source = Path(bpy.data.filepath)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

assert bpy.app.background
before = source == root/record['direct_parent']
assert before or source == out/record['file']
digest = record['direct_parent_sha256' if before else 'sha256']
assert sha(source) == digest
folder = folder/('r04' if before else 'v01')
folder.mkdir(exist_ok=True, parents=True)
manifest = folder/'cameras.json'
assert not manifest.exists()
s = bpy.context.scene
cam = s.camera
assert s.frame_current == 1 and cam.parent == s.objects['TJ • Root']
stage = bpy.data.collections['Review • Horizon and fill']
base = json.loads((out/'v01/day-pilot.json').read_text())['photos']['pilot-day.png']['recipe']
assert s.world.name == base['world'] and s.view_settings.exposure == base['exposure']
s.world.node_tree.nodes['Background'].inputs[1].default_value = base['background']
stage.hide_render = False
s.objects['Studio • matte sweep'].hide_render = True
for name,power in base['lamps'].items():
    s.objects[name].data.energy = power
assert base['sun'] == base['window'] == 0
r = s.render
r.resolution_x, r.resolution_y = 960, 720
r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.use_persistent_data = True
r.use_motion_blur = r.film_transparent = False
s.cycles.samples = 22
s.cycles.use_denoising = True
s.cycles.seed = 5
s.cycles.use_animated_seed = False
s.cycles.adaptive_threshold = .022
seal = s.objects['SM_TJ_AftFrameSeal']
study = dict(source=source.name, sha256=sha(source), script=sha(Path(__file__)),
    blender=bpy.app.version_string, cameras={}, sources={},
    method='Early flight film at 39 s and 65 s. Use the crown of the arch and its screen-right edge on a 960 by 720 grid as approximate framing guides. Same apparent arc in two rectilinear cameras. Real lens has pronounced distortion. Native pixels from top left. No geometric recovery, pilot, lens calibration or identification of the production standard.',
    limitations='Rear-facing inspection from in front of the eye. Different date, aircraft, seat occupancy, background and pose. Arc points include portions hidden in projection. The camera probes return the first surface, including clear panes. A view of the tarmac or body on one sampled ray does not determine what belongs there.')
for file in ('Finish-19/Early-00m39s.jpg','Finish-19/Early-01m05s.jpg',
             'Finish-19/Formation-00m22s.jpg','Finish-19/Formation-00m38s.jpg',
             'Finish-19/Formation-00m38s40.jpg','Finish-19/Angad-Singh-port.jpg',
             'Finish-19/AW-00m31s35.jpg','Cockpit-19/IAF-00m32s8.jpg'):
    group = 'excluded_forward' if 'Formation' in file else 'context'
    study['sources'].setdefault(group,{})[file] = sha(root/'References'/file)
# The shape of the bow constrains the projected arc only. Neither pose is
# presented as the real camera. Use both to assess foreground occlusion.
for tag,eye in [('A',(3.341,.044,2.666)),('B',(3.38,.119,2.666))]:
    cam.data.type = 'PERSP'
    cam.data.sensor_width = 36
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.lens = (eye[0]-2.22)*258*36/960
    cam.data.shift_x = .018-(eye[1]-.044)*258/960
    cam.data.shift_y = -.047
    cam.location = Vector(eye)
    rot = Vector((-1,0,0)).to_track_quat('-Z','Y').to_matrix()@Euler((0,0,math.radians(0))).to_matrix()
    cam.rotation_euler = rot.to_euler()
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    m = cam.matrix_world.copy()

    def project(co):
        x,y,z = world_to_camera_view(s,cam,co)
        return [round(x*960,2), round((1-y)*720,2)]

    def ray(x,y):
        uv = (((x+.5-480)/960+cam.data.shift_x)*36/cam.data.lens,
              ((360-y-.5)/960+cam.data.shift_y)*36/cam.data.lens,-1)
        d = (m.to_3x3()@Vector(uv)).normalized()
        found,point,_,_,obj,_ = s.ray_cast(graph,m.translation+d*cam.data.clip_start,d,distance=1900)
        if found:
            recast = project(point)
            assert max(abs(recast[0]-x-.5),abs(recast[1]-y-.5)) < .1
        return obj.name.removeprefix('SM_TJ_') if found else '-'

    hits = [[x,y,ray(x,y)] for x,y in ((514,302),(511,310),(522,322),(543,327),
                                      (544,327),(550,341),(553,355),(536,355))]
    assert hits[1][2] == 'Spine'
    assert hits[3][2] == ('In_ShoulderTrim_L' if tag == 'A' else 'Backdrop · Tarmac')
    print(tag,hits,flush=True)
    path = folder/(tag+'.png')
    assert not path.exists()
    r.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    study['cameras'][path.name] = dict(sha256=sha(path), eye_root=list(cam.location),
        matrix=[list(row) for row in m], resolution=[960,720], clip=cam.data.clip_start,
        lamp_recipe='v01/pilot-day', samples=s.cycles.samples, exposure=s.view_settings.exposure,
        frame=s.frame_current, shift=[cam.data.shift_x,cam.data.shift_y], lens_mm=cam.data.lens,
        seal_xy=[project(seal.matrix_world@p.co.xyz) for p in seal.data.splines[0].points],
        first_hits=hits)
assert sha(source) == digest
with manifest.open('x') as f:
    json.dump(study,f,indent=2,ensure_ascii=False)
    f.write('\n')
