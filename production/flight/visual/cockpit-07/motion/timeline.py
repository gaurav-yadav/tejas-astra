"""Compare the full saved Phase 7 copy with V80 at every authored frame. No scene writes."""
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import assemble
from shared import bpy, protect, sha


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(values):
    return hashlib.sha256(json.dumps(values, ensure_ascii=False, sort_keys=True,
                                     allow_nan=False).encode()).hexdigest()


def bindings(scene):
    """An action may drive two objects, or a camera object and its lens."""
    data = bpy.data
    users = {}
    for obj in scene.objects:
        for slot in obj.material_slots:
            if slot.material:
                users.setdefault(slot.material.name, set()).add(obj.name)
    rows = []
    for kind, subjects in (("object", scene.objects), ("camera", data.cameras),
                           ("material", data.materials)):
        for subject in subjects:
            owner = subject.node_tree if kind == "material" else subject
            anim = owner.animation_data if owner else None
            if not anim or not anim.action:
                continue
            action = anim.action
            require(len(action.layers) == 1 and len(action.layers[0].strips) == 1
                    and not anim.nla_tracks and anim.action_slot, action.name + " needs separate review")
            bag = action.layers[0].strips[0].channelbag(anim.action_slot)
            paths = sorted((c.data_path, c.array_index) for c in bag.fcurves)
            require(paths and len(set(paths)) == len(paths), "Unexpected channels on " + action.name)
            row = dict(action=action.name, kind=kind, owner=subject.name, channels=len(paths))
            if kind == "material":
                row["assignedTo"] = sorted(users[subject.name])
            rows.append((row, owner, paths))
    require(len(rows) == 35 and len(data.actions) == 32 and
            set(data.actions.keys()) == {row["action"] for row, _, _ in rows}, "Unaccounted action or owner")
    return sorted(rows, key=lambda entry: (entry[0]["action"], entry[0]["kind"], entry[0]["owner"]))


def packed(numbers):
    require(all(map(math.isfinite, numbers)), "Non-finite value")
    return struct.pack("<%df" % len(numbers), *numbers)


def channel(owner, path, index):
    value = owner.path_resolve(path)
    if hasattr(value, "__len__"):
        return value[index]
    require(index == 0, "Invalid scalar index")
    return value


def sample(label):
    scene = bpy.context.scene
    clock = [scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base]
    require(clock == [1, 673, 24, 1] and len(scene.objects) == 775, "Unexpected scene or timeline")
    objects = sorted(scene.objects, key=lambda item: item.name)
    owners = bindings(scene)
    clip = dict(clock=clock, objects=len(objects),
                objectNames=digest([o.name for o in objects]),
                channels=digest([(row, paths) for row, _, paths in owners]),
                markers=sorted([m.frame, m.name, m.camera.name if m.camera else ""]
                               for m in scene.timeline_markers))
    frames = []
    distinct = [set() for _ in owners]
    for frame in range(1, 674):
        scene.frame_set(frame)
        # Read actual properties after dependency graph evaluation. Sampling
        # the original F-curves alone would miss a changed action binding.
        matrices = packed([x for obj in objects for row in obj.matrix_world for x in row])
        flags = bytes(x for o in objects for x in (o.hide_render, o.hide_viewport, o.visible_get()))
        values = []
        for seen, (_, owner, paths) in zip(distinct, owners):
            value = tuple(channel(owner, path, i) for path, i in paths)
            require(all(map(math.isfinite, value)), "Non-finite animated property")
            seen.add(value)
            values.append(value)
        frames.append((frame, scene.camera.name, hashlib.sha256(matrices).hexdigest(),
                       hashlib.sha256(flags).hexdigest(), tuple(values)))
        if frame % 100 == 0:
            print(label, frame, flush=True)
    clip["bindings"] = [dict(row, distinctValues=len(seen)) for seen, (row, _, _) in zip(distinct, owners)]
    return clip, frames, [[(row["owner"], prop, i) for prop, i in paths] for row, _, paths in owners]


def main():
    protect()
    assemble.inputs()
    model = assemble.OUTPUT / assemble.AIRCRAFT
    verified = assemble.check_saved(assemble.OUTPUT)
    before, expected, paths = sample("V80")
    bpy.ops.wm.open_mainfile(filepath=str(model), load_ui=False, use_scripts=False)
    require(model.samefile(bpy.data.filepath), "Reopen failed")
    after, actual, applied = sample("Phase 7")
    require(before == after and paths == applied, "Owner, channel, camera marker or animation coverage changed")
    signs = {}
    for reference, observed in zip(expected, actual, strict=True):
        for field, x, y in zip(("frame", "camera", "world matrices", "visibility"), reference[:4], observed[:4]):
            require(x == y, f"Mismatch at frame {reference[0]} in {field}")
        # Compare Blender values numerically with no epsilon. Save/reopen can
        # flip the sign of zero. Count those cases separately from motion.
        for labels, left, right in zip(paths, reference[4], observed[4], strict=True):
            for label, x, y in zip(labels, left, right, strict=True):
                require(x == y, f"Mismatch at frame {reference[0]} on {label}")
                if x == 0 and math.copysign(1, x) != math.copysign(1, y):
                    signs.setdefault(label, []).append(reference[0])
    protect()
    require(sha(model) == verified["aircraft"], "Saved aircraft changed")
    report = dict(before, frames=len(expected), sourceFrameDigest=digest(expected),
                  savedFrameDigest=digest(actual),
                  signedZeros=[dict(owner=o, property=k, index=i, count=len(frames),
                                    first=frames[0], last=frames[-1])
                               for (o, k, i), frames in signs.items()],
                  master=assemble.V80, aircraft=verified["aircraft"], approval=verified["approval"],
                  blender=bpy.app.version_string, script=sha(Path(__file__)))
    print("MATCHED_TIMELINE", json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
