"""H01-V1 B2 visual regression. From project root, in background Blender:
-- <clean|pair> <fast|full> <label>

Adapted from r14/review/probe.py, r20/review/surfaces.py and r28/review/surfaces.py.
Like those screens, freeze nearby skin in body space at 1. Include shoulders,
well rims and tank art as neighbours. Skip fixed/fixed and same-assembly pairs
(including wheel details against their own support). Triangle overlaps include
possible seam touches. Samples cannot certify visibility or continuous clearance.
"""
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
from collections import defaultdict

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


REGION = (np.array([-2.63, -1.88, -.10]), np.array([4.26, 1.88, 2.25]))
GROUPS = {'FrontSupport'} | {
    part + '_' + side
    for part in ('MainSupport', 'MainLeaf', 'FrontDoor', 'FrontLeaf', 'FrontReturn')
    for side in 'LR'
}
TYRES = {'Front_LTyre', 'Front_RTyre', 'Main_LTyre', 'Main_RTyre'}


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            digest.update(chunk)
    return digest.hexdigest()


def arguments():
    if not bpy.app.background or not bpy.data.filepath:
        raise ValueError('Open an H01-V1 copy in background mode')
    look, mode, label = sys.argv[sys.argv.index('--') + 1:]
    if look not in ('clean', 'pair') or mode not in ('fast', 'full'):
        raise ValueError('Expected -- <clean|pair> <fast|full> <label>')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,95}', label):
        raise ValueError('Use a short filename label starting with a letter or digit')
    project = Path.cwd().resolve()
    base = project / '.research/mk1-exterior'
    source = Path(bpy.data.filepath).resolve(strict=True)
    if (base.resolve() != base or not source.is_relative_to(base)
            or source.suffix.lower() != '.blend' or not source.is_file()):
        raise ValueError('Expected a blend inside .research/mk1-exterior/')
    folder = base / 'tests'
    if folder.resolve() != folder:
        raise ValueError('Unexpected tests directory redirection')
    return source, look, mode, folder / f'{label}-{look}-{mode}.json'


def schedule(mode):
    # The moving secondary cover passes the V4 shoulder between
    # earlier spot checks. Keep these times in the quicker screen too.
    frames = {308.5,310.5,312.5,493.5,495.5,496,497.5,266,267,267.5,268.5,272,273,275.5,277,295,307,528.5,533,538.5,540,1, 145, 157, 169, 181, 193, 205, 217, 306, 319, 324, 500,
              577, 589, 601, 657, 673}
    for start in (241, 469):
        frames.update(range(start, start + 97, 24))
    # The V13 narrow return trial touched its partner briefly at
    # closure. Exercise the same region in both directions on fast runs.
    if mode == 'fast':
        frames.update((329,330.5,332.5,473.5,475.5,477))
    if mode == 'full':
        frames.update((249, 251, 315, 316, 490, 491, 492, 493, 541, 542, 555, 556))
        for start, end in ((193, 217), (241, 337), (469, 565), (577, 601)):
            frames.update(i / 2 for i in range(2 * start, 2 * end + 1))
    return sorted(frames)


def assembly(obj, root):
    # Outermost gear control owns nested wheel, trim and V1 descendants.
    owner = None
    while obj and obj != root:
        if obj.name.startswith('CTRL_TJ_'):
            owner = obj.name[8:]
        obj = obj.parent
    if owner and owner.startswith(('Front', 'Main')):
        if owner not in GROUPS:
            raise ValueError(f'Unclassified gear control {owner}')
        return owner
    return None


def bounds(points):
    return points.min(axis=0), points.max(axis=0)


def touches(a, b):
    return (a[0] <= b[1]).all() and (b[0] <= a[1]).all()


def transform(points, matrix):
    return points @ matrix[:3, :3].T + matrix[:3, 3]


class Surface:
    def __init__(self, evaluated, matrix):
        mesh = evaluated.to_mesh()
        try:
            mesh.calc_loop_triangles()
            if not mesh.loop_triangles:
                raise ValueError(f'No triangles in {evaluated.name}')
            coords = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
            mesh.vertices.foreach_get('co', coords)
            indices = np.empty(len(mesh.loop_triangles) * 3, dtype=np.int32)
            mesh.loop_triangles.foreach_get('vertices', indices)
            self.points = transform(coords.reshape(-1, 3).astype(float), matrix)
            self.faces = indices.reshape(-1, 3)
            self.box = bounds(self.points)
            self.tree = None
        finally:
            evaluated.to_mesh_clear()

    def bvh(self):
        if self.tree is None:
            self.tree = BVHTree.FromPolygons(
                self.points.tolist(), self.faces.tolist(), all_triangles=True)
        return self.tree


def collect(scene, layer, graph, root, tanks, paired):
    groups = defaultdict(list)
    fixed = {}
    excluded = {}
    inverse = root.evaluated_get(graph).matrix_world.inverted()
    for obj in sorted(scene.objects, key=lambda item: item.name):
        if obj.type not in ('MESH', 'CURVE') or not obj.name.startswith('SM_TJ_'):
            continue
        name = obj.name[6:]
        if obj.hide_render or obj.name not in layer.objects:
            excluded[name] = 'hide_render' if obj.hide_render else 'outside view layer'
            continue
        owner = assembly(obj, root)
        if owner:
            groups[owner].append(name)
            continue
        evaluated = obj.evaluated_get(graph)
        matrix = np.asarray(inverse @ evaluated.matrix_world)
        if not touches(REGION, bounds(transform(np.asarray(evaluated.bound_box), matrix))):
            continue
        surface = Surface(evaluated, matrix)
        if touches(REGION, surface.box):
            fixed[name] = surface

    if set(groups) != GROUPS:
        raise ValueError(f'Missing gear groups {sorted(GROUPS - groups.keys())}')
    required = {'Body', 'FrontWell', 'Main_LWell', 'Main_RWell',
                'FrontShoulder_L', 'FrontShoulder_R'}
    if not required.issubset(fixed):
        raise ValueError(f'Missing skin or shoulders {sorted(required - fixed.keys())}')
    for group, members in groups.items():
        if group not in members and 'Support' not in group:
            raise ValueError(f'Missing panel under {group}')
    for side in 'LR':
        support = groups['MainSupport_' + side]
        if 'MainDoor_' + side not in support or 'Main_' + side + 'Tyre' not in support:
            raise ValueError(f'Incomplete main group {side}')
        if 'Front_' + side + 'Tyre' not in groups['FrontSupport']:
            raise ValueError(f'Missing front tyre {side}')
    optional = sorted(tanks.intersection(fixed))
    if bool(optional) != paired or not tanks.isdisjoint(set().union(*groups.values())):
        raise ValueError('Unexpected optional tank membership')
    return dict(sorted(groups.items())), fixed, optional, excluded


def sample(scene, graph, root, groups, fixed, frame):
    scene.frame_set(int(frame), subframe=frame % 1)
    world = root.evaluated_get(graph).matrix_world.copy()
    inverse = world.inverted()
    controls = {}
    wheels = {}
    moving = {}
    boxes = {}
    for key, names in groups.items():
        control = scene.objects['CTRL_TJ_' + key].evaluated_get(graph)
        controls[key] = np.asarray(inverse @ control.matrix_world).round(7).tolist()
        items = {}
        for name in names:
            obj = scene.objects['SM_TJ_' + name].evaluated_get(graph)
            surface = Surface(obj, np.asarray(inverse @ obj.matrix_world))
            items[name] = surface
            if name in TYRES:
                wheels[name] = dict(bounds=np.asarray(surface.box).round(7).tolist(),
                                    floor=round(float(transform(surface.points, np.asarray(world))[:, 2].min()), 7))
        moving[key] = items
        limits = np.asarray([item.box for item in items.values()])
        boxes[key] = limits[:, 0].min(axis=0), limits[:, 1].max(axis=0)

    findings = []
    checked = 0

    def compare(left, right, neighbours):
        nonlocal checked
        for name, a in moving[left].items():
            for other, b in neighbours:
                if not touches(a.box, b.box):
                    continue
                checked += 1
                count = len(a.bvh().overlap(b.bvh()))
                if count:
                    pair = f'{left} / {name} | {right} / {other}'
                    findings.append(dict(frame=frame, pair=pair, triangles=count))

    for key, box in boxes.items():
        compare(key, 'fixed', [(n, item) for n, item in fixed.items() if touches(box, item.box)])
    for left, right in itertools.combinations(groups, 2):
        if touches(boxes[left], boxes[right]):
            compare(left, right, moving[right].items())
    return dict(frame=frame, checked=checked, findings=findings, wheels=wheels, controls=controls)


def main():
    source, look, mode, output = arguments()
    digest = sha(source)
    scene = bpy.context.scene
    layer = bpy.context.view_layer
    root = scene.objects['TJ • Root']
    extra = layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
    tanks = {obj.name[6:] for obj in extra.collection.all_objects if obj.name.startswith('SM_TJ_')}
    saved = scene.frame_current, scene.frame_subframe, extra.exclude
    frames = schedule(mode)
    try:
        extra.exclude = look == 'clean'
        scene.frame_set(1)
        layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        groups, fixed, optional, excluded = collect(scene, layer, graph, root, tanks, look == 'pair')
        samples = [sample(scene, graph, root, groups, fixed, frame) for frame in frames]
    finally:
        extra.exclude = saved[2]
        scene.frame_set(saved[0], subframe=saved[1])
        layer.update()

    if sha(source) != digest:
        raise RuntimeError('Input changed during sweep')
    findings = [hit for row in samples for hit in row['findings']]
    contacts = defaultdict(list)
    for hit in findings:
        contacts[hit['pair']].append([hit['frame'], hit['triangles']])
    report = dict(
        source=digest, sha256=digest, script=sha(Path(__file__)),
        file=str(source.relative_to(Path.cwd().resolve())), blender=bpy.app.version_string,
        look=look, mode=mode, tanks=look == 'pair', optional_in_region=optional,
        frames=frames, nposes=len(frames), assemblies=groups, static=sorted(fixed),
        excluded=excluded, region=[point.tolist() for point in REGION],
        scope='SM_TJ_ meshes and curves including V1 descendants. Evaluated moving triangles '
              'against other assemblies and frame-1 body-space neighbours in region. '
              'Includes fixed shoulders and skin. Omits within-group and fixed/fixed pairs. '
              'Wheel bounds in body space, floor is minimum world Z. Review sampled overlaps visually.',
        checked=sum(row['checked'] for row in samples), contacts=contacts,
        findings=findings, samples=samples)
    output.parent.mkdir(exist_ok=True)
    with output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, separators=(',', ':'), allow_nan=False)
        stream.write('\n')
    print(output, digest, len(frames), 'poses', len(findings), 'frame/pair findings')


if __name__ == '__main__':
    main()
