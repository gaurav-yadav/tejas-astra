"""Offline V83 artwork inventory. From the project root use Blender with
-b --factory-startup --disable-autoexec --python-exit-code 1 -P production/flight/visual/cockpit-11/transfer_cabin.py
"""
import csv
import importlib.util
import io
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
C09_DIR = HERE.parent / 'cockpit-09'
V82 = 'b38bb963119a77ff51ad691a08cd0f0469d582611ef7b1998bacd4862a21bfcf'
C10 = 'C10 • Upper seat'
C11 = 'C11 • Inner ledges'


def require(ok, label):
    if not ok:
        raise ValueError(f'V83 transfer mismatch or unsafe path: {label}')


def modules():
    previous = sys.dont_write_bytecode
    search = sys.path[:]
    try:
        sys.dont_write_bytecode = True
        # Load a private instance so publish can only target the new build.
        spec = importlib.util.spec_from_file_location('cabin_transfer_base', C09_DIR / 'transfer.py')
        base = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(base)
        base.require = require
        base.OUTPUT = ROOT / 'build/Tejas-Mk1-V83'
        require(base.ROOT == ROOT, 'project root')
        sys.path[:0] = [str(C09_DIR), str(HERE)]
        import geometry
        import forms
        import rim_parts
        require(Path(geometry.__file__).resolve() == C09_DIR / 'geometry.py'
                and Path(forms.__file__).resolve() == HERE.parent / 'cockpit-08/forms.py'
                and Path(rim_parts.__file__).resolve() == HERE / 'rim_parts.py'
                and Path(rim_parts.upper.__file__).resolve() == HERE.parent / 'cockpit-10/upper.py',
                'art modules')
        return base, forms, geometry, rim_parts
    finally:
        sys.path[:] = search
        sys.dont_write_bytecode = previous


def check_counts(record, prefix):
    counts = {name.removeprefix(prefix): part['triangles'] for name, part in record['parts'].items()}
    after = record['triangles']['after']
    require(counts == after['parts'] and sum(counts.values()) == after['stations'], 'station triangles')


def inventory(base, scene, forms, geometry, rim, controls, seat, cabin):
    upper = rim.upper
    lap = set(upper.LAP)
    require(len(forms.NAMES) == 11 and len(lap) == 2 and lap <= set(geometry.NAMES), 'inherited names')
    require(len(upper.NAMES) == 15 and len(rim.SILLS) == 2, 'new names')
    atlases = {name: 'C09' for name in lap}
    atlases.update(dict.fromkeys(upper.NAMES, 'C10'))
    atlases.update(dict.fromkeys(rim.SILLS, 'C11'))
    changes = cabin['parts']
    require(len(atlases) == 19 and changes.keys() == atlases.keys(), 'V83 parts')
    for name, atlas in atlases.items():
        part = changes[name]
        require(part['atlas'] == atlas and part['motion'] == 'fixed', name)
    require(set(cabin['canopy']['fixed']) == set(changes), 'fixed cabin')
    for name in lap:
        require(seat['parts'][name]['motion'] == 'fixed', name)
    updated = {**seat['parts'], **{name: changes[name] for name in lap}}
    inherited = base.inventory(scene, forms, geometry, controls['parts'], updated)
    table = io.StringIO()
    table.write(inherited.decode('utf-8'))
    writer = csv.writer(table, lineterminator='\n')
    seen = {forms.PREFIX + key for key in forms.NAMES} | set(geometry.NAMES)
    for names, material, uv in ((upper.NAMES, C10, 'UV_C10'), (rim.SILLS, C11, 'UV_C11')):
        for name in names:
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
            part = changes[name]
            require(triangles >= faces > 0 and (faces, triangles) == (part['faces'], part['triangles']), name)
            writer.writerow([name, mesh.name, material, uv, faces, triangles, 'fixed'])
    require(len(seen) == 50, 'inventory')
    return table.getvalue().encode('utf-8')


def extract(base, controls, seat, cabin):
    maps = cabin['maps']
    require(set(maps) == {'C09', 'C10', 'C11'} and cabin['lower']['original'] == seat['maps'],
            'seat map lineage')
    files = base.textures(base.C08, controls['maps'],
                          {'tj_c08_controls', 'tj_c08_height', 'tj_c08_light', 'tj_c08_rm'}, 'tj_c08_controls')
    for label, material, colour in (('C09', base.C09, 'tj_c09_seat'),
                                    ('C10', C10, 'tj_c10_back'),
                                    ('C11', C11, 'tj_c11_trim')):
        surface = 'tj_' + label.lower() + '_surface'
        files.update(base.textures(material, maps[label], {colour, surface}, colour))
    require(len(files) == 10, 'packed maps')
    return files


def main():
    require(bpy.app.background and {'--factory-startup', '--disable-autoexec'} <= set(sys.argv)
            and not {'-y', '--enable-autoexec'}.intersection(sys.argv)
            and not bpy.data.filepath, 'use -b --factory-startup --disable-autoexec without a blend file')
    base, forms, geometry, rim = modules()
    controls, seat, cabin = [base.receipt(f'cockpit-{i:02d}') for i in (8, 9, 10)]
    require(controls['v80'] == seat['v80'] == cabin['v80'] == base.digest(ROOT / 'Tejas-Mk1.blend'), 'V80')
    require(controls['aircraft_sha256'] == seat['v81'] == cabin['v81'] == geometry.V81
            == base.digest(geometry.INPUT), 'V81')
    require(seat['aircraft_sha256'] == cabin['v82'] == V82 == rim.upper.V82
            == base.digest(base.SOURCE), 'V82')
    for key in ('phase7', 'approval'):
        require(controls[key] == seat[key] == cabin[key], key)
    for record in (controls, seat, cabin):
        check_counts(record, forms.PREFIX)
    source = ROOT / 'production/art/Tejas-Mk1/Tejas-Mk1-V83.blend'
    require(base.digest(source) == cabin['aircraft_sha256'], source)
    result = bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    require(result == {'FINISHED'} and Path(bpy.data.filepath) == source and not bpy.data.libraries, source)
    scene = bpy.context.scene
    for label, revision, parent in (('C08', 'V81', controls['phase7']), ('C09', 'V82', geometry.V81),
                                    ('C10', 'V83', V82), ('C11', 'V83', V82)):
        require(scene.get(label + ' revision') == revision and scene.get(label + ' parent') == parent, label)
    table = inventory(base, scene, forms, geometry, rim, controls, seat, cabin)
    files = extract(base, controls, seat, cabin)
    require(base.digest(source) == cabin['aircraft_sha256'], source)
    base.publish(table, files)


if __name__ == '__main__':
    main()
