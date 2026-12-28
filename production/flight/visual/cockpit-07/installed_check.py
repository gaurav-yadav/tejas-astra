"""Check Mac Studio display placement on complete V80 with and without the chosen finish."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

import bpy
from mathutils import Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assemble

VIEWS = ("Pilot", "Panel", "Upper panel", "HUD")


def pane_points(obj):
    """Map a three-by-three grid inside the cut corners to the installed plane."""
    mesh = obj.data
    polygon, = mesh.polygons
    active = mesh.uv_layers.active
    render, = [layer for layer in mesh.uv_layers if layer.active_render]
    assert active.name == "Studio", obj.name
    uv = np.array([active.data[i].uv[:] for i in polygon.loop_indices])
    np.testing.assert_allclose(uv, [render.data[i].uv[:] for i in polygon.loop_indices], atol=1e-6)
    points = np.array([obj.matrix_world @ mesh.vertices[i].co for i in polygon.vertices])
    rows = np.c_[uv, np.ones(len(uv))]
    mapping, _, rank, _ = np.linalg.lstsq(rows, points, rcond=None)
    assert rank == 3, obj.name
    np.testing.assert_allclose(rows @ mapping, points, atol=1e-6, rtol=0)
    return [Vector((u, v, 1) @ mapping) for v in (.85, .5, .15) for u in (.15, .5, .85)]


def sample(scene, name, points, camera):
    """Nominal Studio 16:9 gate. Count the first geometric hit, regardless of transparency."""
    origin, focus, lens = camera
    eye = Vector(origin)
    rotation = (Vector(focus) - eye).to_track_quat("-Z", "Y").inverted()
    deps = bpy.context.evaluated_depsgraph_get()
    projected, hits = [], 0
    for point in points:
        x, y, z = rotation @ (point - eye)
        assert z < 0, name
        u, v = .5 - x * lens / (36 * z), .5 + y * lens / (20.25 * z)
        projected.append((u, v))
        if 0 <= u <= 1 and 0 <= v <= 1:
            ray = point - eye
            hit, loc, _, _, first, _ = scene.ray_cast(deps, eye, ray.normalized(), distance=ray.length + .0001)
            assert hit and first.name == name and (loc - point).length < .0001, (name, first)
            hits += 1
    assert all(projected[i][0] < projected[i+1][0] for i in (0, 1, 3, 4, 6, 7)), name
    assert all(projected[i][1] < projected[i+3][1] for i in range(6)), name
    return dict(centre=[round(x, 5) for x in projected[4]], hits=hits)


def check(source, approved):
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    assert Path(bpy.data.filepath).samefile(source) and len(bpy.context.scene.objects) == 775
    # Import only after opening the isolated V80 file. The normal input guard still applies.
    from shared import apply, protect
    import seated
    from rig import Rig
    from receiver import Receiver
    from viewport import Studio, EXTRA, SIDES, UPPER

    protect()
    if approved:
        # The appearance modules bind to the scene at import. Load them on this pass only.
        import whole
        import variant
        slots, graphs = variant.slots(), variant.graphs()
        apply("controls")
        changed, _, _ = whole.check_scope(slots, graphs)
        reference = json.loads((assemble.PILOT.parent / "assembly.json").read_bytes())
        variant.compare(reference["build"]["installed"], whole.finish(changed))

    anchors = seated.seat_adapter.check(bpy.context.scene)
    rig = Rig()
    reader = Receiver(rig, source.parent)
    reader.active = True
    seat = Studio(rig, reader, [])
    bpy.context.view_layer.update()
    grips = seated.motion(seat)
    lamps = seated.lamps(seat)
    textures = seated.displays(seat)
    assert len(seat.panes) == len(SIDES + UPPER) == 6
    result = {}
    for label, obj in zip(SIDES + UPPER, seat.panes):
        points = pane_points(obj)
        row = {k: sample(rig.scene, obj.name, points, EXTRA[k]) for k in VIEWS}
        assert [row[k]["hits"] for k in VIEWS] == [9, 9, 3 if label == "centre" else 9, 0], label
        result[label] = row
    protect()
    return dict(anchors=anchors, grips=grips, lamps=lamps, images=textures, placement=result)


def main():
    if not bpy.app.background or bpy.data.filepath or not __debug__:
        raise RuntimeError("Run in a fresh background Blender process without an input file")
    assemble.inputs()
    base = assemble.ROOT / ".research/phase5"
    if Path.cwd() != assemble.ROOT or base.resolve() != base:
        raise RuntimeError("Run from the project root with a local .research/phase5 folder")
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="seat-check-", dir=base) as work:
        source = Path(work) / "V80-live.blend"
        shutil.copyfile(assemble.MASTER, source)
        assert assemble.checksum(source) == assemble.V80
        original = check(source, False)
        selected = check(source, True)
        assert original == selected, "Studio checks differ between V80 and the approved finish"
        assert assemble.checksum(source) == assemble.V80
    assemble.inputs()
    record = dict(blender=bpy.app.version_string, source=assemble.V80, approval=assemble.APPROVAL,
                  matched=selected, scope="Studio in memory, neutral grip, synthetic images. No viewport or DCS.")
    print("INSTALLED_CHECK", json.dumps(record, sort_keys=True))


if __name__ == "__main__":
    main()
