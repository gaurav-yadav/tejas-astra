"""Background Blender on an isolated V80 copy, then -- candidate.blend fresh.json."""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / "cockpit-07"))
import assemble


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def scratch(path):
    path = Path(path).absolute()
    require(path == path.resolve() and path.is_relative_to(ROOT / ".research"), "Use isolated paths")
    return path


def reopen(path):
    result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    require(result == {"FINISHED"} and path.samefile(bpy.data.filepath)
            and not bpy.data.libraries, "Cannot verify standalone " + path.name)
    return bpy.context.scene


def sample(scene, names, timeline, variant):
    clock = [scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base]
    require(clock == [1, 673, 24, 1], "Unexpected presentation clock")
    objects = [scene.objects[name] for name in names]
    owners = timeline.bindings(scene)
    curves = {a.name: variant.curves(a) for a in bpy.data.actions}
    keys = hashlib.sha256(json.dumps(curves, sort_keys=True, allow_nan=False).encode()).hexdigest()
    settings = []
    for _, owner, _ in owners:
        anim = owner.animation_data
        slot = anim.action_slot
        bag = anim.action.layers[0].strips[0].channelbag(slot)
        settings.append((slot.identifier, anim.action_blend_type, anim.action_influence,
                         anim.action_extrapolation, anim.use_nla,
                         sorted((c.data_path, c.array_index, c.extrapolation, c.mute,
                                 [(k.handle_left_type, k.handle_right_type, k.easing)
                                  for k in c.keyframe_points]) for c in bag.fcurves)))
    state = dict(clock=clock, objects=len(objects), objectNames=timeline.digest(names),
                 hierarchy=timeline.digest([(o.type, variant.name(o.parent), o.parent_type,
                                             o.parent_bone, o.rotation_mode) for o in objects]),
                 markers=sorted((m.frame, m.name, variant.name(m.camera)) for m in scene.timeline_markers),
                 actions=len(curves), keys=keys, actionSettings=timeline.digest(settings),
                 bindings=[row for row, _, _ in owners],
                 channels=timeline.digest([(row, paths) for row, _, paths in owners]))
    frames = []
    for frame in range(1, 674):
        scene.frame_set(frame)
        matrices = timeline.packed([x for obj in objects for row in obj.matrix_world for x in row])
        flags = bytes(x for o in objects for x in (o.hide_render, o.hide_viewport, o.visible_get()))
        values = tuple(timeline.channel(owner, path, index)
                       for _, owner, paths in owners for path, index in paths)
        require(all(map(math.isfinite, values)), f"Invalid property at {frame}")
        frames.append((frame, scene.camera.name, hashlib.sha256(matrices).hexdigest(),
                       hashlib.sha256(flags).hexdigest(), values))
    return state, frames


def main():
    require(bpy.app.background and Path.cwd() == ROOT, "Run in background from project root")
    trial, report = map(scratch, sys.argv[sys.argv.index("--") + 1:])
    source = scratch(bpy.data.filepath)
    require(report.suffix == ".json" and report.parent.is_dir() and not report.exists(),
            "Choose an absent JSON report in an existing directory")
    require(trial.suffix == ".blend" and trial.is_file() and not trial.samefile(source),
            "Choose a separate aircraft copy")
    # shared.protect() calls mkdir(exist_ok=True) on import.
    require(scratch(".research/phase7").is_dir(), "Missing Phase 7 scratch directory")
    baseline = ROOT / "production/art/Tejas-Mk1/Tejas-Mk1-V81.blend"
    manifest = ROOT / "production/evidence/cockpit-08/manifest.json"
    record = json.loads(manifest.read_text(encoding="utf8"))
    inputs = {assemble.MASTER: assemble.V80, source: assemble.V80,
              baseline: record["aircraft_sha256"], trial: assemble.checksum(trial)}

    def check_inputs():
        for path, expected in inputs.items():
            require(path.is_file() and path.resolve() == path and path.stat().st_nlink == 1
                    and assemble.checksum(path) == expected, "Changed or shared input " + path.name)

    check_inputs()
    sys.path.insert(0, str(HERE.parent / "cockpit-07/motion"))
    import timeline
    import variant

    scene = reopen(source)
    names = sorted(scene.objects.keys())
    require(len(names) == record["inherited"]["objects"] == 775, "Incomplete V80 baseline")
    before, expected = sample(scene, names, timeline, variant)
    require(before["keys"] == record["inherited"]["keys"], "V80 keys differ from the inherited action fingerprint")
    scene = reopen(trial)
    added = sorted(set(scene.objects.keys()) - set(names))
    after, actual = sample(scene, names, timeline, variant)
    for key in before:
        require(before[key] == after[key], "Mismatch in " + key)
    zeros = 0
    for left, right in zip(expected, actual, strict=True):
        for field, a, b in zip(("frame", "camera", "world matrices", "visibility", "channels"),
                               left, right, strict=True):
            require(a == b, f"Mismatch at frame {left[0]} in {field}")
        zeros += sum(x == 0 and math.copysign(1, x) != math.copysign(1, y)
                     for x, y in zip(left[-1], right[-1], strict=True))
    result = dict(before, frames=len(expected), addedObjects=added, signedZeroDifferences=zeros,
                  master=assemble.V80, source_sha256=inputs[source], aircraft_sha256=inputs[trial],
                  sourceFrameDigest=timeline.digest(expected), savedFrameDigest=timeline.digest(actual),
                  blender=bpy.app.version_string, script=assemble.checksum(Path(__file__)))
    check_inputs()
    require(scratch(report) == report, "Report path changed")
    with report.open("x", encoding="utf8") as output:
        output.write(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print("MATCHED_TIMELINE", trial.name, len(expected), flush=True)


if __name__ == "__main__":
    main()
