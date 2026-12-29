"""Run explicitly with Blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-08/extract.py"""
import csv
import hashlib
import io
import json
import stat
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = ROOT / 'production/art/Tejas-Mk1/Tejas-Mk1-V81.blend'
MANIFEST = ROOT / 'production/evidence/cockpit-08/manifest.json'
OUTPUT = ROOT / 'build/Tejas-Mk1-V81'
MATERIAL = 'C08 • Flight deck controls'
UV = 'UV_C08'


def require(ok, label):
    if not ok:
        raise ValueError(f'C08 mismatch or unsafe path: {label}')


def inventory(parts):
    # Load the local naming conventions without leaving a bytecode cache.
    sys.path.insert(0, str(HERE))
    previous = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        import forms
        require(Path(forms.__file__).resolve() == HERE / 'forms.py', 'forms')
    finally:
        sys.dont_write_bytecode = previous
        sys.path.pop(0)

    require(len(parts) == 11 and set(parts) == set(forms.NAMES), 'parts')
    table = io.StringIO()
    writer = csv.writer(table, lineterminator='\n')
    writer.writerow(['object', 'material', 'uv', 'faces', 'triangles', 'windows_candidate'])
    for key in forms.NAMES:
        name = forms.PREFIX + key
        obj = bpy.context.scene.objects[name]
        require(obj.type == 'MESH' and obj.name == name, name)
        mesh = obj.data
        require(len(obj.material_slots) == 1 and obj.active_material
                and obj.active_material.name == MATERIAL
                and all(p.material_index == 0 for p in mesh.polygons), name)
        require(len(mesh.uv_layers) == 1 and mesh.uv_layers.active.name == UV
                and mesh.uv_layers[UV].active_render, name)
        faces = len(mesh.polygons)
        triangles = len(mesh.loop_triangles)
        require((faces, triangles) == (parts[key]['faces'], parts[key]['triangles']), name)
        candidate = '603' if key == 'PowerGrip' else 'fixed'
        writer.writerow([name, MATERIAL, UV, faces, triangles, candidate])
    return table.getvalue().encode('utf-8')


def textures(maps):
    require(set(maps) == {'tj_c08_controls', 'tj_c08_height', 'tj_c08_light', 'tj_c08_rm'}, 'maps')
    nodes = bpy.data.materials[MATERIAL].node_tree.nodes
    images = [node.image for node in nodes if node.type == 'TEX_IMAGE']
    require(len(images) == 4 and {im.name for im in images} == {k + '.png' for k in maps}, MATERIAL)
    files = {}
    for image in images:
        key = image.name[:-4]
        space = 'sRGB' if key == 'tj_c08_controls' else 'Non-Color'
        require(image.colorspace_settings.name == space and len(image.packed_files) == 1, key)
        raw = image.packed_files[0].packed_file.data
        require(raw.startswith(b'\x89PNG\r\n\x1a\n') and hashlib.sha256(raw).hexdigest() == maps[key], key)
        files[image.name] = raw
    return files


def check_path(path, directory):
    info = path.lstat()
    require(not (getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT), path)
    if directory:
        require(stat.S_ISDIR(info.st_mode) and not path.is_mount(), path)
    else:
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, path)


def publish(table, maps):
    folder = OUTPUT / 'Textures'
    files = {folder / name: raw for name, raw in maps.items()}
    files[OUTPUT / 'C08.csv'] = table
    OUTPUT.parent.mkdir(exist_ok=True)
    check_path(OUTPUT.parent, True)
    try:
        OUTPUT.mkdir()
    except FileExistsError:
        check_path(OUTPUT, True)
        check_path(folder, True)
        require({p.name for p in OUTPUT.iterdir()} == {'Textures', 'C08.csv'}, OUTPUT)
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
            and not {'-y', '--enable-autoexec'}.intersection(sys.argv), 'use -b --disable-autoexec')
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    with SOURCE.open('rb') as stream:
        require(hashlib.file_digest(stream, 'sha256').hexdigest() == manifest['aircraft_sha256'], SOURCE)
    result = bpy.ops.wm.open_mainfile(filepath=str(SOURCE), load_ui=False, use_scripts=False)
    require(result == {'FINISHED'} and Path(bpy.data.filepath) == SOURCE, SOURCE)
    publish(inventory(manifest['parts']), textures(manifest['maps']))


if __name__ == '__main__':
    main()
