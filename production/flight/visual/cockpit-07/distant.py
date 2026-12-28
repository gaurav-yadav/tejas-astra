"""Reversible V80 visibility trial. Run in background Blender on an isolated copy."""
from array import array
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p/'production/flight/live3d').is_dir())
V80 = '09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd'
HEAD = 'H01 • 01  /  Control head'
FRAME = 'H01 • 02  /  Display frame'
SIDES = ('left', 'centre', 'right')
# Explicit leaf meshes only. Never disable a whole collection.
DETAIL = {'H01 • '+s: HEAD for s in ('Crowned keys A', 'Surrounding 29 keys',
          'Recesses and retainers', 'Outer captive wells', 'Control head fixings')}
DETAIL.update({'H01 • Strip keys '+s: FRAME for s in 'LR'})
DETAIL.update({f'H01 • {s}  /  {part}': FRAME for s in SIDES
               for part in ('Ten square keys', 'Eight annular keys', 'Three rockers')})
KEEP = {'SM_TJ_In_KeypadHousing', 'H01 • Three indexed dials', 'H01 • Recessed optical mask',
        'H01 • Five split windows', 'H01 • Reeded test lens', 'H01 • Short controls and bushings'}
KEEP.update('SM_TJ_In_'+kind+s for kind in ('Frame_', 'Display_') for s in SIDES)
KEEP.update(f'H01 • {s}  /  {part}' for s in SIDES
            for part in ('optical flange', 'BRT wheel', 'Shelf and fixings'))


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def guard(bpy):
    path = Path(bpy.data.filepath).resolve()
    master = ROOT/'Tejas-Mk1.blend'
    require(bpy.app.background and path.is_file() and path.suffix=='.blend'
            and path.is_relative_to(ROOT/'.research') and not path.samefile(master),
            'Use a separate V80 file under .research in background mode')
    for p in (master, path):
        require(sha256(p.read_bytes()).hexdigest()==V80, 'V80 file mismatch: '+p.name)
    return path


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def evaluated(obj, graph):
    """Same visible-surface scope as Studio inventory, with a shape signature."""
    target = obj.evaluated_get(graph)
    mesh = target.to_mesh()
    try:
        require(mesh is not None, 'Cannot evaluate '+obj.name)
        h = sha256()
        for items, prop, width, fmt in ((mesh.vertices,'co',3,'f'), (mesh.edges,'vertices',2,'i'),
               (mesh.loops,'vertex_index',1,'i'), (mesh.polygons,'loop_start',1,'i'),
               (mesh.polygons,'material_index',1,'i')):
            values = array(fmt,[0])*(width*len(items))
            if values:
                items.foreach_get(prop,values)
            h.update(values)
        # Each face with n corners contributes n-2 triangles.
        return len(mesh.loops)-2*len(mesh.polygons), h.hexdigest()
    finally:
        target.to_mesh_clear()


def action(block):
    animation = getattr(block,'animation_data',None)
    return animation.action.name if animation and animation.action else None


def snapshot(bpy):
    layer = bpy.context.view_layer
    layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    scene = bpy.context.scene
    objects, flags, surfaces = {}, {}, {}
    for o in scene.objects:
        visible = o.visible_get(view_layer=layer)
        flags[o.name] = (visible, o.hide_get(view_layer=layer), o.hide_render)
        objects[o.name] = (
            o.type, o.data.name if o.data else None, o.parent.name if o.parent else None,
            sorted(c.name for c in o.users_collection), o.hide_viewport,
            [v for row in o.matrix_basis for v in row],
            [v for row in o.matrix_world for v in row] if o.name not in DETAIL else None,
            action(o), action(o.data), [(m.name, m.type) for m in o.modifiers],
            [(s.link, s.material.name if s.material else None) for s in o.material_slots])
        if visible and o.type in {'MESH','CURVE','FONT','SURFACE','META'}:
            surfaces[o.name] = evaluated(o,graph)
    curves = {a.name: digest([(f.data_path, f.array_index, f.extrapolation,
              [(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation)
               for k in f.keyframe_points]) for l in a.layers for t in l.strips
              for bag in t.channelbags for f in bag.fcurves]) for a in bpy.data.actions}
    anim = (scene.frame_current, scene.frame_subframe, curves,
            {m.name:action(m.node_tree) for m in bpy.data.materials if action(m.node_tree)})
    return objects, flags, surfaces, anim


def compare(before, now, hidden):
    objects, flags, surfaces, anim = before
    current, visibility, measured, actions = now
    require(anim==actions, 'Animation or frame changed')
    for a,b,label in ((objects,current,'Object'), (flags,visibility,'Visibility'),
                      (surfaces,measured,'Evaluated surface')):
        expected = a
        if hidden and a is flags:
            expected = {**a, **dict.fromkeys(DETAIL,(False, True, True))}
        elif hidden and a is surfaces:
            expected = {k:v for k,v in a.items() if k not in DETAIL}
        changed = sorted(k for k in expected.keys() | b.keys() if expected.get(k)!=b.get(k))
        require(not changed, f'{label} mismatch: {changed[:6]}')
    return dict(visibleSurfaces=len(measured), triangles=sum(t for t,_ in measured.values()))


@contextmanager
def trial():
    """Set the pose and camera before entering. Render inside, then inspect report."""
    import bpy
    path = guard(bpy)
    scene, layer = bpy.context.scene, bpy.context.view_layer
    initial = snapshot(bpy)
    objects, flags, surfaces, anim = initial
    missing = sorted((KEEP | DETAIL.keys()) - surfaces.keys())
    require(not missing, 'Expected visible cockpit parts: '+str(missing))
    require(all(flags[n]==(True,False,False) for n in KEEP | DETAIL.keys()),
            'Expected render-visible cockpit parts')
    targets = []
    for name, group in DETAIL.items():
        o = scene.objects[name]
        require(o.type=='MESH' and o.parent==scene.objects['TJ • Root'] and not o.children
                and not o.constraints and not o.animation_data and not o.data.animation_data
                and not o.data.shape_keys and [c.name for c in o.users_collection]==[group],
                'Unexpected non-static or shared detail: '+name)
        targets.append((o, o.select_get(view_layer=layer)))
    active = layer.objects.active
    report = dict(source=V80, frame=anim[0], blender=bpy.app.version_string,
                  before=compare(initial,initial,False), hidden={n:surfaces[n][0] for n in DETAIL},
                  retained=sorted(KEEP), otherObjects=len(objects)-len(DETAIL),
                  animationSHA256=digest(anim), actions=len(anim[2]), restored=False)
    try:
        for o,_ in targets:
            o.hide_render = True
            o.hide_set(True,view_layer=layer)
        report['distant'] = compare(initial,snapshot(bpy),True)
        reduction = report['before']['triangles']-report['distant']['triangles']
        require(reduction==sum(report['hidden'].values()) and reduction>0, 'Triangle delta mismatch')
        report['removedTriangles'] = reduction
        yield report
    finally:
        for o,_ in targets:
            o.hide_set(False,view_layer=layer)
            o.hide_render = False
        layer.update()
        for o,selected in targets:
            if o.select_get(view_layer=layer)!=selected:
                o.select_set(selected,view_layer=layer)
        if layer.objects.active!=active:
            layer.objects.active = active
        report['after'] = compare(initial,snapshot(bpy),False)
        require(guard(bpy)==path, 'Preview source changed')
        report['restored'] = True


if __name__=='__main__':
    with trial() as result:
        pass
    print('TEJAS_DISTANT '+json.dumps(result,sort_keys=True), flush=True)
