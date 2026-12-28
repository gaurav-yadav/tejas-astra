"""Background Blender worker for assemble.py. Retain the complete aircraft."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assemble
import appearance_guard
from shared import bpy, apply, protect, source, sha
import pilot
import variant


def check(ok, problem):
    if not ok:
        raise RuntimeError(problem)


def cockpit():
    """Use the very same test as the separate pilot, with the aircraft still installed."""
    selected = pilot.snapshot()
    reference = json.loads(assemble.PILOT.read_text(encoding="utf-8"))
    for key in ("members", "layout", "materialGraphSizes", "images", "materialCount"):
        check(selected[key] == reference[key], "Approved pilot mismatch: " + key)
    check(selected["poses"].keys() == reference["poses"].keys(), "Missing sampled canopy poses")
    check(selected["poses"] == reference["poses"],
          "Pilot transforms differ from the 16 approved samples. Compare Blender version and host rounding.")
    return dict(members=len(selected["members"]), images=len(selected["images"]),
                materials=selected["materialCount"], frames=len(selected["poses"]),
                pilotLayout=selected["layout"], transforms=variant.digest(selected["poses"]),
                referencePoseMatch=selected["poses"] == reference["poses"])


def check_scope(old_slots, old_graphs):
    cabin = pilot.selected()
    slots = variant.slots()
    graphs = variant.graphs()
    assigned = {name for name in slots if slots[name] != old_slots[name]}
    check(len(assigned) == 113 and assigned <= cabin, "Outside-cabin material assignment")
    changed = {m for m in graphs if graphs[m] != old_graphs.get(m)}
    users = {name for name, row in slots.items() if any(m in changed for link, m in row)}
    check(users and users <= cabin, "Cockpit shader used by exterior: " + str(sorted(users - cabin)))
    check(len([m for m in changed if m.startswith("C06 • ")]) == 62, "Cabin material count")
    return sorted(changed), len(assigned), len(users)


def finish(changed):
    return dict(slots=variant.digest(variant.slots()), graphs=variant.digest(variant.graphs()),
                palette=variant.digest(variant.palette(changed)), cockpit=cockpit())


def main():
    mode, arg = sys.argv[sys.argv.index("--") + 1:]
    folder = Path(arg).resolve()
    model, record = folder / assemble.AIRCRAFT, folder / assemble.REPORT
    check(__debug__ and mode in {"build", "verify"}, "Expected the normal assembly command")
    check(source.parent.parent == assemble.ROOT / ".research" and source.parent.name.startswith("whole-"),
          "Expected a disposable V80 input")
    check(folder == (source.parent / "result" if mode == "build" else assemble.OUTPUT),
          "Unexpected output folder")
    check(not bpy.data.libraries, "Linked libraries in V80")
    assemble.inputs()
    if mode == "build":
        check(not any(folder.iterdir()), "Refusing to replace an existing study")
    else:
        assemble.check_saved(folder)

    preserved = variant.snapshot()
    initial_slots, initial_graphs = variant.slots(), variant.graphs()
    exterior = appearance_guard.fingerprint(bpy.context.scene, pilot.selected())
    check((preserved["objects"], preserved["actions"], preserved["packed"]) == (775, 32, 108),
          "Unexpected full aircraft inventory")
    apply("controls")
    variant.compare(preserved, variant.snapshot())
    changed, assigned, users = check_scope(initial_slots, initial_graphs)
    installed = finish(changed)
    appearance_guard.verify(exterior, appearance_guard.fingerprint(bpy.context.scene, pilot.selected()))
    if mode == "build":
        check(bpy.ops.wm.save_as_mainfile(filepath=str(model), compress=True, relative_remap=False,
                                           copy=True) == {"FINISHED"}, "Could not save copy")

    digest = sha(model)
    bpy.ops.wm.open_mainfile(filepath=str(model), load_ui=False, use_scripts=False)
    check(model.samefile(bpy.data.filepath) and not bpy.data.libraries, "Reopen failed")
    variant.compare(preserved, variant.snapshot())
    variant.compare(installed, finish(changed))
    scope = appearance_guard.verify(exterior, appearance_guard.fingerprint(bpy.context.scene, pilot.selected()))
    print("OUTSIDE_PILOT", json.dumps(scope, sort_keys=True), flush=True)
    check(sha(model) == digest, "Output changed during verification")
    protect()
    result = dict(approval=assemble.APPROVAL, recipe=assemble.RECIPE, master=assemble.V80,
                  aircraft=digest, blender=bpy.app.version_string, bytes=model.stat().st_size,
                  preserved=preserved, changedMaterials=len(changed), slotOverrides=assigned,
                  materialUsers=users, installed=installed)
    if mode == "build":
        with record.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2, sort_keys=True)
            stream.write("\n")
    else:
        original = assemble.check_saved(folder)
        if original["blender"] != result["blender"]:
            print("Reopened in another Blender version. Checking all recorded fields except version.",
                  flush=True)
        variant.compare({**original, "blender": result["blender"]}, result)
    print("Reopened complete Phase 7 aircraft", json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
