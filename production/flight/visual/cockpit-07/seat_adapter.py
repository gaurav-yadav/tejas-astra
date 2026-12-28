"""Read-only PilotTrial preflight, before any Studio overlays are attached.

validate(rows) takes a JSON object keyed by object name. check(scene) collects
the same rows from a loaded copy. Neither checks pixels, motion or DCS.
"""
ROOT, CAMERA = 'TJ • Root', 'Review • Eye'
PREFIX, LAMPS = 'SM_TJ_In_', 'H01 • Five split windows'
# Studio viewport.py, glass.upper(), lights.Indicators and V80 face bindings.
PANES = {PREFIX + 'Display_' + side: (0, 'H01 • Zone ' + label) for side, label in (
    ('left', 'Display  /  optical cover'), ('centre', 'V21_Display_centre'),
    ('right', 'V21_Display_right'))}
UPPER = {
    PREFIX + 'Standby_L': (3, 'H01 • Zone Study15_left'),
    PREFIX + 'Standby_R': (3, 'H01 • Zone Study15_right'),
    PREFIX + 'KeypadHousing': (5, 'H01 • Recessed LCD'),
}
ANCHORS = {**PANES, **UPPER, LAMPS: (3, 'H01 • Opaque split window')}
STATIC = ['SM_TJ_CabinGlassEdge'] + [PREFIX + part for part in (
    'CentreGrip', 'GripCap', 'GripCrown', 'ThumbRest', 'BootBand', 'PowerGrip',
    'Frame_left', 'Frame_centre', 'Frame_right')]
TYPES = {ROOT: 'EMPTY', CAMERA: 'CAMERA', **dict.fromkeys([*STATIC, *ANCHORS], 'MESH')}


def validate(rows):
    """Return a small inventory or raise ValueError listing incompatible bindings."""
    errors = []
    for name, kind in TYPES.items():
        row = rows.get(name)
        if not isinstance(row, dict) or row.get('type') != kind:
            errors.append(f'{name}: expected {kind}')
            continue
        if row.get('parent') != (None if name == ROOT else ROOT):
            errors.append(f'{name}: parent changed')
        if name not in ANCHORS:
            continue
        slot, material = ANCHORS[name]
        slots = row.get('slots')
        if not isinstance(slots, list) or len(slots) <= slot or slots[slot] != material:
            errors.append(f'{name}: slot {slot} must hold {material}')
        if not row.get('faces'):
            errors.append(f'{name}: slot {slot} has no faces')
        if name in PANES and (row.get('vertices') != 4 or row.get('faces') != 1
                              or row.get('usable_quad') is not True):
            errors.append(f'{name}: need a single quad with Y and Z spans')
        if name in UPPER and row.get('front') is not True:
            errors.append(f'{name}: no eye-facing glass polygon')
        if name == LAMPS and row.get('windows') != list(range(5)):
            errors.append(f'{name}: expected five occupied lamp regions')
    if errors:
        raise ValueError('\n'.join(errors))
    return dict(required_objects=len(TYPES), camera=CAMERA, display_anchors=6, windows=5)


def check(scene):
    """Read original meshes and effective object slots, as Studio does."""
    rows = {}
    for name in TYPES:
        obj = scene.objects.get(name)
        if obj is None:
            continue
        row = rows[name] = dict(type=obj.type, parent=obj.parent.name if obj.parent else None)
        if name not in ANCHORS or obj.type != 'MESH':
            continue
        slot = ANCHORS[name][0]
        row['slots'] = [s.material.name if s.material else None for s in obj.material_slots]
        faces = [f for f in obj.data.polygons if f.material_index == slot]
        row['faces'] = len(faces)
        if name in PANES:
            verts = obj.data.vertices
            row['vertices'] = len(verts)
            row['usable_quad'] = (len(obj.data.polygons) == len(faces) == 1
                                  and len(set(faces[0].vertices)) == 4
                                  and all(len({v.co[i] for v in verts}) > 1 for i in (1, 2)))
        elif name in UPPER:
            rotation = obj.matrix_world.to_3x3()
            # glass.upper uses the largest face unless it points away.
            front = max(faces, key=lambda f: f.area, default=None)
            if front and (rotation @ front.normal).x > 0:
                front = max((f for f in faces if (rotation @ f.normal).x < -.9),
                            key=lambda f: f.area, default=None)
            row['front'] = front is not None and front.area > 0
        else:
            ys = [(obj.matrix_world @ f.center).y for f in faces]
            row['windows'] = sorted({min(range(5), key=lambda i: abs(.1798-.0163*i-y))
                                     for y in ys})
    return validate(rows)
