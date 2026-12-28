"""Read the slots that actually receive faces on protected Blender copies."""
from pathlib import Path, PureWindowsPath
import hashlib
import json
import re
import sys


# A bevel can turn a parked point into a triangle of area ~1e-19 on reevaluation.
# The threshold is <0.000003 of one square texel even on a 16K map.
AREA_MIN = 1e-14


def measure(uv):
    """Describe raw UV triangles only. No assumptions about shader transforms or tiling."""
    import numpy as np
    if uv.ndim != 3 or uv.shape[1:] != (3, 2) or not len(uv) or not np.isfinite(uv).all():
        raise ValueError("Expected finite, nonempty UV triangles")
    uv = uv.astype(np.float64)
    u, v = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    area = .5*np.abs(u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0])
    return dict(triangles=len(area), lowArea=int(np.count_nonzero(area <= AREA_MIN)),
                outsideUnit=int(np.any((uv < 0) | (uv > 1), axis=(1, 2)).sum()),
                lower=uv.min(axis=(0, 1)).tolist(), upper=uv.max(axis=(0, 1)).tolist())


def samples(info, active):
    names = set()
    for node in info["image_nodes"]:
        names.update(node["named_uv"])
        if node["active_uv"] and active:
            names.add(active)
    return sorted(names)


def inspect_surface(source, mesh, row, materials):
    """Use evaluated polygon slots. A well-formed active UV may be completely unused."""
    import numpy as np
    row["modifiers"] = [m.type for m in source.modifiers if m.show_viewport]
    checks = []
    for b in row["bindings"]:
        if b["material"]:
            names = samples(materials[b["material"]], row["render_uv"])
            if names:
                checks.append((b, names))
    if not checks:
        return
    mesh.calc_loop_triangles()
    triangles = mesh.loop_triangles
    corners = np.empty((len(triangles), 3), dtype=np.int32)
    polygons = np.empty(len(triangles), dtype=np.int32)
    slots = np.empty(len(mesh.polygons), dtype=np.int32)
    triangles.foreach_get("loops", corners.ravel())
    triangles.foreach_get("polygon_index", polygons)
    mesh.polygons.foreach_get("material_index", slots)
    face_slots = slots[polygons]
    layers = {}
    for binding, names in checks:
        indices = corners[face_slots == binding["slot"]]
        result = binding["uvTriangles"] = {}
        for name in names:
            if name not in row["uv"]:
                continue  # material_check already reports missing layers
            if name not in layers:
                data = mesh.uv_layers[name].uv
                values = np.empty((len(data), 2), dtype=np.float32)
                data.foreach_get("vector", values.ravel())
                layers[name] = values
            result[name] = measure(layers[name][indices])


CASES = {"clean": 1, "canopy": 73, "moving": 289, "stowed": 337, "brakes": 601,
         "pair": 1, "cap": 601, "spread": 601}


def check_state(report):
    names = {r["name"] for group in report["groups"].values() for r in group}
    case = report["case"]
    expected = {"SM_TJ_V1_Chute" + ("Open" if case in {"cap", "spread"} else "Closed") + side
                for side in ("_L", "_R")}
    if case == "pair":
        expected |= {"SM_TJ_Tank" + kind + "_" + s for kind in ("Blend", "Shell", "Graphic") for s in "LR"}
    if case == "spread":
        expected |= {"SM_TJ_V1_Fabric" + s for s in ("Canopy", "Fan", "Trail")}
    actual = {k for k in names if k.startswith(("SM_TJ_V1_ChuteOpen", "SM_TJ_V1_ChuteClosed",
                                               "SM_TJ_V1_Fabric", "SM_TJ_Tank"))}
    if report["frame"] != CASES[case] or actual != expected:
        raise ValueError(f"Incorrect pose or visible options for {case}: {actual ^ expected}")


def path_class(value):
    """Never publish, resolve or follow an embedded path from the artist's machine."""
    if not value.strip():
        return "Blank"
    if value.startswith("//"):
        return "Blender relative"
    if value.startswith("/") or PureWindowsPath(value).is_absolute():
        return "Absolute"
    return "Relative"


def packed_images(bpy):
    result = {}
    for image in bpy.data.images:
        if image.type in {"RENDER_RESULT", "COMPOSITING"}:
            continue
        packed, = image.packed_files
        data = packed.packed_file.data
        if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) != packed.packed_file.size:
            raise ValueError("Unexpected packed payload: " + image.name)
        result[image.name] = dict(imagePath=path_class(image.filepath), packedPath=path_class(packed.filepath),
                                  bytes=len(data), png=hashlib.sha256(data).hexdigest())
    return result


def inventory(bpy, check, packed):
    report = check.audit(inspect_surface)
    # Report packed orphan candidates by name without emitting image paths.
    users = {}
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            image = getattr(node, "image", None)
            if image:
                users.setdefault(image.name, set()).add(mat.name)
    for key, info in report["images"].items():
        info["directMaterials"] = sorted(users.get(key, []))
        info.update(packed[key])
    return report


def main():
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    from shared import bpy, out, source, sha, protect
    import assemble
    import material_check

    tag, *aircraft = sys.argv[sys.argv.index("--")+1:]
    if not re.fullmatch("[A-Za-z0-9_-]+", tag) or aircraft not in ([], ["--v80-only"]):
        raise ValueError("Supply a fresh local tag and optionally --v80-only.")
    assemble.inputs()
    dest = out / tag
    if dest.resolve() != dest or dest.exists() or dest.is_symlink():
        raise ValueError("Use a new folder under .research/phase7")
    paths = {"v80": source}
    if not aircraft:
        assemble.check_saved(assemble.OUTPUT)
        paths["assembled"] = assemble.OUTPUT / assemble.AIRCRAFT
    scripts = {s: sha(here/s) for s in ("maps.py", "material_check.py")}
    dest.mkdir()
    for revision, file in paths.items():
        digest = sha(file)
        if revision == "assembled":
            bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False, use_scripts=False)
        if not Path(bpy.data.filepath).samefile(file) or bpy.data.libraries:
            raise ValueError("Expected the selected self-contained aircraft")
        scene = bpy.context.scene
        layer = bpy.context.view_layer
        packed = packed_images(bpy)
        tanks = layer.layer_collection.children["01  •  Tejas Mk1"].children["10  |  Tank pair"]
        if not tanks.exclude or scene.frame_current != 1:
            raise ValueError("Expected the clean parked copy")
        for case, frame in CASES.items():
            scene.frame_set(frame)
            tanks.exclude = case != "pair"
            if case in {"cap", "spread"}:
                for side in ("L", "R"):
                    for state, hidden in (("Open", False), ("Closed", True)):
                        obj = scene.objects["SM_TJ_V1_Chute" + state + "_" + side]
                        obj.hide_render = obj.hide_viewport = hidden
            if case == "spread":
                for end in ("Canopy", "Fan", "Trail"):
                    obj = scene.objects["SM_TJ_V1_Fabric" + end]
                    obj.hide_render = obj.hide_viewport = False
            layer.update()
            report = inventory(bpy, material_check, packed)
            report.update(aircraft=revision, sha256=digest, case=case, auditScripts=scripts)
            check_state(report)
            with (dest / f"{revision}.{case}.json").open("x", encoding="utf-8") as log:
                json.dump(report, log, indent=1, allow_nan=False)
            print("MAP", revision, case, frame, len(report["materials"]), flush=True)
        if sha(file) != digest:
            raise ValueError("Aircraft changed during audit")
        protect()
    if scripts != {s: sha(here/s) for s in scripts}:
        raise ValueError("Audit code changed during collection")


if __name__ == "__main__":
    main()
