"""Inventory the actual V93 aircraft after reopening an isolated copy in Blender."""
from pathlib import Path
import json
import sys
import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
from sill_ends import NAME, V92, check, verify, digest

EVIDENCE = ROOT/'production/evidence'
OUT = EVIDENCE/'cockpit-31'


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def inventory():
    src = Path(bpy.data.filepath)
    check(bpy.app.background and '--disable-autoexec' in sys.argv and
          '--factory-startup' in sys.argv and src.resolve() == src and
          src.is_relative_to(ROOT/'.research') and src.stat().st_nlink == 1, 'isolated copy')
    study = read(OUT/'sweep.json')
    before = read(EVIDENCE/'cockpit-29/manifest.json')
    motion = read(OUT/'motion.json')
    signature = digest(src)
    check(signature == study['study'] == motion['aircraft_sha256'], 'candidate')
    check(study['original'] == before['aircraft_sha256'] == V92, 'V92')
    check(motion['addedObjects'] == [NAME] and motion['frames'] == 673, 'timeline')
    s = bpy.context.scene
    verify(s)
    check(not bpy.data.libraries and s.frame_current == 1 and s.frame_end == 673, 'opening state')
    check(s['C08 appearance'] == before['approval'] and
          s['C29 revision'] == s['C30 revision'] == 'V92', 'inherited artwork')
    check(s.camera.name == 'Review • Eye', 'opening camera')
    screen = bpy.data.workspaces['Layout'].screens[0]
    view = [a.spaces.active for a in screen.areas if a.type == 'VIEW_3D']
    check(any(a.shading.type == 'MATERIAL' and a.region_3d.view_perspective == 'CAMERA'
              for a in view), 'Layout camera')
    meshes = [o.data for o in s.objects if o.type == 'MESH']
    obj = s.objects[NAME]
    data = obj.data
    check(len(data.uv_layers) == 0, 'unexpected UV')
    raw = sum(len(m.loop_triangles) for m in meshes)
    graph = bpy.context.evaluated_depsgraph_get()
    tri = sum(len(o.evaluated_get(graph).data.loop_triangles)
              for o in s.objects if o.type == 'MESH')
    packed = sum(bool(img.packed_files) for img in bpy.data.images)
    check(len(s.objects) == study['inherited']['objects'] + 1 == 776, 'objects')
    check(len(meshes) == study['inherited']['meshes'] + 1 == 519, 'mesh objects')
    check(packed == study['inherited']['packed'] == before['packed_images'] == 118, 'image count')
    check(tri == before['triangles']['after']['scene_mesh_sum'] + len(data.loop_triangles),
          ('evaluated mesh triangle sum', tri, raw))
    check(digest(src) == signature and digest(ROOT/'Tejas-Mk1.blend') == before['v80'], 'preservation')
    return dict(aircraft_sha256=signature, v92=V92, v80=before['v80'], approval=before['approval'],
                blender=bpy.app.version_string, camera=s.camera.name, objects=len(s.objects),
                mesh_objects=len(meshes), packed_images=packed, evaluated_mesh_triangles=tri,
                original_mesh_triangles=raw,
                part=dict(name=NAME, parent=obj.parent.name, vertices=len(data.vertices),
                          faces=len(data.polygons), triangles=len(data.loop_triangles),
                          material=data.materials[0].name, uv_layers=len(data.uv_layers)),
                sweep=digest(OUT/'sweep.json'), motion=digest(OUT/'motion.json'))


if __name__ == '__main__':
    record = inventory()
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if args:
        dest = Path(args[0]).absolute()
        check(len(args) == 1 and dest.name == 'manifest.json' and dest.resolve() == dest and
              dest.is_relative_to(ROOT/'.research') and not dest.is_symlink(), 'fresh manifest')
        with dest.open('x', encoding='utf8') as out:
            out.write(json.dumps(record, indent=2, sort_keys=True)+'\n')
    else:
        check(read(OUT/'manifest.json') == record, 'published inventory')
    print('V93 verified', record['aircraft_sha256'], 'packed', record['packed_images'])
