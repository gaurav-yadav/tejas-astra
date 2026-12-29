"""Offline V82 artwork inventory. From the project root use Blender with
-b --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-09/transfer.py
"""
import csv
import hashlib
import io
import json
from pathlib import Path
import stat
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = ROOT / 'production/art/Tejas-Mk1/Tejas-Mk1-V82.blend'
OUTPUT = ROOT / 'build/Tejas-Mk1-V82'
C08 = 'C08 • Flight deck controls'
C09 = 'C09 • Seat and centre control'


def require(ok, label):
    if not ok:
        raise ValueError(f'V82 transfer mismatch or unsafe path: {label}')


def check_path(path, directory):
    info = path.lstat()
    require(not (getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT), path)
    if directory:
        require(stat.S_ISDIR(info.st_mode) and not path.is_mount(), path)
    else:
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, path)


def check_input(path):
    for component in reversed(path.relative_to(ROOT).parents):
        if component.parts:
            check_path(ROOT / component, True)
    check_path(path, False)


def receipt(revision):
    path = ROOT / 'production/evidence' / revision / 'manifest.json'
    check_input(path)
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    check_input(path)
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inventory(scene, forms, geometry, parts, updated):
    require(set(parts) == set(forms.NAMES) and 'PowerGrip' in parts, 'C08 parts')
    moving = set(geometry.MOVING)
    require(set(updated) == set(geometry.NAMES) and len(updated) == 22, 'C09 parts')
    require(len(moving) == 5 and moving <= set(updated), 'centre group')
    for name, item in updated.items():
        require(item['motion'] == ('centre' if name in moving else 'fixed'), 'Motion ' + name)
    table = io.StringIO()
    writer = csv.writer(table, lineterminator='\n')
    writer.writerow(['object', 'mesh', 'material', 'uv', 'faces', 'triangles', 'motion_group'])
    seen = set()

    def record(name, material, uv, group, expected=None):
        obj = scene.objects[name]
        require(obj.type == 'MESH' and obj.name == name and name not in seen, name)
        seen.add(name)
        mesh = obj.data
        require(len(obj.material_slots) == 1 and obj.active_material
                and obj.active_material.name == material
                and all(p.material_index == 0 for p in mesh.polygons), name)
        require(len(mesh.uv_layers) == 1 and mesh.uv_layers.active.name == uv
                and mesh.uv_layers[uv].active_render, name)
        faces = len(mesh.polygons)
        triangles = len(mesh.loop_triangles)
        require(faces > 0 and triangles >= faces, name)
        if expected is not None:
            require((faces, triangles) == (expected['faces'], expected['triangles']), name)
        writer.writerow([name, mesh.name, material, uv, faces, triangles, group])

    for key in forms.NAMES:
        group = 'power grip' if key == 'PowerGrip' else 'fixed'
        record(forms.PREFIX + key, C08, 'UV_C08', group, parts[key])
    for name in geometry.NAMES:
        group = 'centre grip' if name in moving else 'fixed'
        record(name, C09, 'UV_C09', group, updated[name])
    return table.getvalue().encode('utf-8')


def textures(material, maps, keys, colour):
    require(set(maps) == keys, material)
    nodes = bpy.data.materials[material].node_tree.nodes
    images = [node.image for node in nodes if node.type == 'TEX_IMAGE']
    require(len(images) == len(keys) and {im.name for im in images} == {k + '.png' for k in keys}, material)
    files = {}
    for image in images:
        key = image.name[:-4]
        space = 'sRGB' if key == colour else 'Non-Color'
        require(image.colorspace_settings.name == space and len(image.packed_files) == 1, key)
        raw = image.packed_files[0].packed_file.data
        require(raw.startswith(b'\x89PNG\r\n\x1a\n') and hashlib.sha256(raw).hexdigest() == maps[key], key)
        files[image.name] = raw
    return files


def publish(table, maps):
    folder = OUTPUT / 'Textures'
    files = {folder / name: raw for name, raw in maps.items()}
    files[OUTPUT / 'controls.csv'] = table
    OUTPUT.parent.mkdir(exist_ok=True)
    check_path(OUTPUT.parent, True)
    try:
        OUTPUT.mkdir()
    except FileExistsError:
        check_path(OUTPUT, True)
        check_path(folder, True)
        require({p.name for p in OUTPUT.iterdir()} == {'Textures', 'controls.csv'}, OUTPUT)
        require({p.name for p in folder.iterdir()} == set(maps), folder)
        for path, raw in files.items():
            check_path(path, False)
            require(path.read_bytes() == raw, path)
        print('Verified', OUTPUT)
        return

    folder.mkdir()
    for path, raw in files.items():
        with path.open('xb') as stream:
            stream.write(raw)
    print('Created', OUTPUT)


def main():
    require(bpy.app.background and '--disable-autoexec' in sys.argv
            and not {'-y', '--enable-autoexec'}.intersection(sys.argv)
            and not bpy.data.filepath, 'use -b --disable-autoexec without a blend file')
    previous = sys.dont_write_bytecode
    search = sys.path[:]
    try:
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(HERE))
        import geometry
        import forms
        require(Path(geometry.__file__).resolve() == HERE / 'geometry.py'
                and Path(forms.__file__).resolve() == HERE.parent / 'cockpit-08/forms.py', 'art modules')
    finally:
        sys.path[:] = search
        sys.dont_write_bytecode = previous

    parent = receipt('cockpit-08')
    current = receipt('cockpit-09')
    require(current['v81'] == parent['aircraft_sha256'] == geometry.V81 == digest(geometry.INPUT), 'V81')
    require(digest(SOURCE) == current['aircraft_sha256'], SOURCE)
    result = bpy.ops.wm.open_mainfile(filepath=str(SOURCE), load_ui=False, use_scripts=False)
    require(result == {'FINISHED'} and Path(bpy.data.filepath) == SOURCE, SOURCE)
    scene = bpy.context.scene
    require(scene.get('C08 revision') == 'V81' and scene.get('C09 revision') == 'V82'
            and scene.get('C09 parent') == geometry.V81 and not bpy.data.libraries, 'scene lineage')
    table = inventory(scene, forms, geometry, parent['parts'], current['parts'])
    maps = textures(C08, parent['maps'], {'tj_c08_controls', 'tj_c08_height', 'tj_c08_light', 'tj_c08_rm'},
                    'tj_c08_controls')
    maps.update(textures(C09, current['maps'], {'tj_c09_seat', 'tj_c09_surface'}, 'tj_c09_seat'))
    publish(table, maps)


if __name__ == '__main__':
    main()
