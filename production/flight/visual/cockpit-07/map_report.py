"""Check the Windows material worksheets or rebuild them from local Blender inventories."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys

import assemble
from maps import AREA_MIN, CASES, check_state, samples

HERE = Path(__file__).resolve().parent
DEST = assemble.PILOT.parent / "mapping"
LOCAL = assemble.ROOT / ".research/phase7"
SCRIPTS = ("maps.py", "material_check.py", "map_report.py")
TABLES = ("images.csv", "samplers.csv", "bindings.csv")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def csv_file(columns, rows):
    stream = io.StringIO(newline="")
    table = csv.writer(stream, lineterminator="\n")
    table.writerow(columns)
    for row in sorted(rows):
        check(all(not str(x).startswith(("=", "@", "+", "-", "\t", "\r")) for x in row),
              "Unexpected spreadsheet formula prefix")
        table.writerow(row)
    return stream.getvalue().encode("utf-8")


def used(doc):
    """Exclude the review set. Use only face assignments from this evaluated state."""
    check_state(doc)
    groups = {r["name"]: key for key, records in doc["groups"].items()
              if key != "presentation" for r in records}
    rows = {r["name"]: r for key, records in doc["groups"].items()
            if key != "presentation" for r in records}
    bindings = [(row, b) for row in rows.values() for b in row["bindings"]]
    materials = {b["material"]: doc["materials"][b["material"]] for row, b in bindings}
    images = {name: doc["images"][name] for m in materials.values() for name in m["images"]}
    check(all(r["state"] == "packed" for r in images.values()), "Expected packed images")
    check(all(not r["hide_render"] for r in rows.values()), "Different visibility in render")
    check(all(m["family"] != "unresolved" for m in materials.values()), "Unresolved shader")
    check(all(not n["unresolved"] for m in materials.values() for n in m["image_nodes"]),
          "Unresolved image coordinate path")
    assignments = []
    issues = []
    for row, b in bindings:
        m = materials[b["material"]]
        for reason in b.get("issues", []):
            issues.append([row["name"], b["slot"], b["faces"], reason])
        maps = b.get("uvTriangles", {})
        check(sorted(maps) == samples(m, row["render_uv"]), "Missing UV measurements")
        if m["images"]:
            check(maps and all(x["lowArea"] < x["triangles"] for x in maps.values()),
                  "No usable UV area for an image material")
            assignments.append((row, b))
    check(issues == [["SM_TJ_FinBase", 0, 5913, "missing_attribute:TJ_BrakeOverlap"]],
          f"Unexpected attribute or binding warnings: {issues[:4]}")
    checks = [u for _, b in assignments for u in b["uvTriangles"].values()]
    metrics = dict(surfaces=len(rows), usedSlots=len(bindings), materials=len(materials),
                   objectSlots=sum(b["override"] for _, b in bindings),
                   unusedSlots=sum(r["unused_slots"] for r in rows.values()),
                   noUV=sum(not r["uv"] for r in rows.values()), images=len(images),
                   imageSlots=len(assignments), imageUVChecks=len(checks),
                   imageMaterials=sum(bool(m["images"]) for m in materials.values()),
                   namedMaterials=sum(bool(m["named_uv"]) for m in materials.values()),
                   multipleMaps=sum(len(b["uvTriangles"]) > 1 for _, b in assignments),
                   nonDefault=sum(any(k != row["render_uv"] for k in b["uvTriangles"])
                                  for row, b in assignments),
                   withLowArea=sum(u["lowArea"] > 0 for u in checks),
                   families=dict(Counter(m["family"] for m in materials.values())),
                   coordinateObjects=sorted({v for m in materials.values() for v in m["coordinate_objects"]}),
                   mappingReview=dict(Counter(v for m in materials.values() for v in m["mapping_review"])),
                   beyondUnitTile=sum(u["outsideUnit"] > 0 for u in checks),
                   alpha=sum(m["alpha_used"] for m in images.values()),
                   colorSpaces=dict(Counter(m["colorspace"] for m in images.values())))
    return groups, rows, materials, images, metrics


def same_surface(a, b):
    """Require identical names, counts and flags. Blender UV bounds use float32."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same_surface(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same_surface(x, y) for x, y in zip(a, b))
    if isinstance(a, float):
        return abs(a - b) <= 1e-7
    return a == b


def remember(objects, mats, state, seen_objects, seen_shaders):
    """Pose may change the user list. Check each shared object and material itself."""
    for name, row in objects.items():
        check(same_surface(seen_objects.setdefault(name, row), row),
              f"Assignment or UV change in {state}: {name}")
    for name, mat in mats.items():
        data = {key: value for key, value in mat.items() if key != "users"}
        check(seen_shaders.setdefault(name, data) == data, f"Sampler or dependency change in {state}: {name}")


def same_mappings(old, new):
    """Compare measured UV assignments between V80 and the assembled copy."""
    def coordinates(row):
        layers = [[b["slot"], b["faces"], b.get("uvTriangles")] for b in row["bindings"]]
        return [row["type"], row["uv"], row["render_uv"], layers]
    check(old.keys() == new.keys(), "Visible aircraft sets differ")
    for name in old:
        check(same_surface(coordinates(old[name]), coordinates(new[name])),
              "UV assignment or measured coverage changed on " + name)


def check_fin(report, source, script):
    check(report["source"] == source and report["script"] == script and report["object"] == "SM_TJ_FinBase"
          and report["material"] == "M_TJ_V11End_V10Base_Airframe" and report["attribute"] == "TJ_BrakeOverlap"
          and report["size"] == [1200, 408] and set(report["views"]) == {"port", "starboard"},
          "Wrong fin-base evidence")
    for side, values in report["views"].items():
        check(set(values) == {"Mask", "Base Color", "Roughness", "Normal"}, "Incomplete fin test")
        coverage = values["Mask"]["pixels"]
        check(20000 <= coverage <= 1200*408 and values["Mask"]["maximum"] == values["Mask"]["minimum"] == 0
              and values["Mask"]["one"]["overOneMillionth"] == coverage
              and values["Mask"]["one"]["maxAbs"] >= .99, "Weak fin control on " + side)
        for key, item in values.items():
            check(item["pixels"] == coverage and item["zero"]["maxAbs"] == 0
                  and item["zero"]["overOneMillionth"] == 0 and item["one"]["maxAbs"] > 1e-6
                  and 0 < item["one"]["overOneMillionth"] <= coverage, f"Fin test failed on {side} {key}")


def merge_values(row):
    return " | ".join(map(str, row))


def describe(folder):
    verified = assemble.check_saved(assemble.OUTPUT)
    log = dict(source=assemble.V80, approval=assemble.APPROVAL, assembled=verified["aircraft"],
               blender=verified["blender"], cases=CASES, lowAreaLimit=AREA_MIN,
               data={}, warnings=[], animated={})
    connections, assignments = defaultdict(set), defaultdict(set)
    collectors = {f: sha((HERE/f).read_bytes()) for f in SCRIPTS if f != "map_report.py"}
    outside, measured = {}, {}
    image_usage = defaultdict(set)
    alpha = set()
    for version, digest in (("V80", assemble.V80), ("Assembled", verified["aircraft"])):
        summary = log["data"][version] = {}
        seen_objects, seen_shaders = {}, {}
        for state, frame in CASES.items():
            doc = json.loads((folder / f"{version.lower()}.{state}.json").read_text(encoding="utf-8"))
            check((doc["aircraft"], doc["sha256"], doc["blender"], doc["case"], doc["frame"]) ==
                  (version.lower(), digest, log["blender"], state, frame), "Unexpected inventory input")
            check(doc["auditScripts"] == collectors, "Stale inventory code")
            groups, objects, mats, images, metrics = used(doc)
            summary[state] = metrics
            if state == "clean":
                clean = objects
                log["animated"][version] = sorted(k for k, v in mats.items() if v["animated_trees"])
                if version == "V80":
                    assets = doc["images"]
            check(doc["images"].keys() == assets.keys(), "Packed image list changed")
            for name, image in doc["images"].items():
                reference = assets[name]
                fields = ("size", "colorspace", "state", "alpha_mode", "bytes", "png", "packedPath", "imagePath")
                check(all(image[key] == reference[key] for key in fields), f"Packed image changed: {name}")
            common = objects.keys() & clean.keys()
            remember(objects, mats, state, seen_objects, seen_shaders)
            if state in {"canopy", "moving", "stowed", "brakes"}:
                check(objects.keys() == clean.keys() and summary["clean"] == metrics, "Unexpected pose delta")
            if version == "V80":
                outside[state] = set(images)
                measured[state] = objects
            else:
                same_mappings(measured[state], objects)
            check(outside[state] == set(images), "Installed image set differs from V80")
            for image, info in images.items():
                image_usage[image].add(state)
                if info["alpha_used"]:
                    alpha.add(image)
            if state not in ("clean", "pair", "cap", "spread"):
                continue
            for name, row in objects.items():
                if state != "clean" and (name in common or state == "spread" and "V1_Fabric" not in name):
                    continue
                for b in row["bindings"]:
                    mat = mats[b["material"]]
                    flags = list(b.get("issues", []))
                    if not row["uv"]:
                        flags.append("No UV")
                    if "HOOK" in row["modifiers"]:
                        flags.append("Check moving mesh")
                    if mat["animated_trees"]:
                        flags.append("Animated material")
                    if mat["images"] and row["type"] != "MESH":
                        flags.append("Evaluated " + row["type"])
                    link = "Object" if b["override"] else "Data"
                    assignments[(state, groups[name], name, row["type"], b["slot"], link,
                                 b["faces"], b["material"], mat["family"], merge_values(flags),
                                 row["render_uv"], merge_values(mat["named_uv"]),
                                 merge_values(mat["attributes"]), merge_values(mat["coordinates"]),
                                 merge_values(mat["coordinate_objects"]), merge_values(mat["procedures"]),
                                 merge_values(mat["mapping_review"]))].add(version)
                    for issue in b.get("issues", []):
                        note = [name, b["material"], b["slot"], b["faces"], issue]
                        if note not in log["warnings"]:
                            log["warnings"].append(note)
                    for tex in mat["image_nodes"]:
                        layers = list(tex["named_uv"]) + ([row["render_uv"]] if tex["active_uv"] else [])
                        check(layers, "Sampler lacks a resolved UV")
                        for layer in layers:
                            counts = b["uvTriangles"][layer]
                            connections[(state, name, b["slot"], link,
                                         b["material"], " / ".join(tex["groups"]+[tex["node"]]), tex["image"],
                                         merge_values(tex["outputs"]), layer, row["render_uv"],
                                         tex["extension"], tex["interpolation"], tex["projection"],
                                         merge_values(tex["transforms"]), merge_values(tex["other_sources"]),
                                         "Yes" if mat["animated_trees"] else "", counts["triangles"],
                                         counts["lowArea"], counts["outsideUnit"])].add(version)
    check(len(assets) == len({m["png"] for m in assets.values()}) == 108, "Packed artwork count")
    log["packed"] = dict(images=len(assets), bytes=sum(m["bytes"] for m in assets.values()),
                         observed=len(image_usage), imagePaths=dict(Counter(m["imagePath"] for m in assets.values())),
                         packedPaths=dict(Counter(m["packedPath"] for m in assets.values())))

    def paired(table):
        return ((("Both" if len(v) == 2 else next(iter(v))),) + k for k, v in table.items())
    def visible(name):
        active = image_usage[name]
        return "Clean" if "clean" in active else " | ".join(sorted(active)) or "Not observed"
    files = {
        "images.csv": csv_file(["Image", "Use", "Width", "Height", "Color space", "Alpha mode",
                                "Alpha output used", "Image path class", "Packed path class", "PNG bytes",
                                "Packed PNG SHA-256", "V80 direct material references"],
                               ((n, visible(n), *v["size"], v["colorspace"], v["alpha_mode"],
                                 "Yes" if n in alpha else "", v["imagePath"], v["packedPath"], v["bytes"], v["png"],
                                 merge_values(v["directMaterials"])) for n, v in assets.items())),
        "samplers.csv": csv_file(["Revision", "First state", "Object", "Slot", "Link", "Material", "Sampler",
                                  "Image", "Output", "Sampled UV", "Render UV", "Extension", "Interpolation",
                                  "Projection", "Upstream operations",
                                  "Other inputs", "Animated tree", "Triangles", "Low area", "Outside 0 to 1"],
                                 paired(connections)),
        "bindings.csv": csv_file(["Revision", "First state", "Group", "Object", "Type", "Slot", "Link",
                                  "Faces", "Material", "Family", "Review", "Render UV", "Named UVs",
                                  "Attributes", "Coordinates", "Reference objects", "Node types", "Flags"],
                                 paired(assignments))}
    log["scripts"] = {f: sha((HERE/f).read_bytes()) for f in SCRIPTS}
    log["files"] = {k: sha(raw) for k, raw in files.items()}
    files["summary.json"] = (json.dumps(log, sort_keys=True, indent=1) + "\n").encode()
    return files


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--raw", metavar="TAG", help="Compare a fresh full inventory with the published tables")
    cli.add_argument("--fin", metavar="TAG", help="Use a local fin_check.py record when publishing")
    cli.add_argument("--write", action="store_true", help="Create tables in an empty evidence location")
    args = cli.parse_args()
    assemble.inputs()
    if args.write and not (args.raw and args.fin) or args.fin and not args.write:
        cli.error("Publish with --raw TAG --fin TAG --write")
    if args.fin:
        check(re.fullmatch("[A-Za-z0-9_-]+", args.fin), "Unexpected fin trial tag")
    fin_file = (LOCAL/args.fin if args.fin else DEST)/"fin.json"
    check(fin_file.resolve() == fin_file, "Expected local fin evidence")
    fin = json.loads(fin_file.read_text(encoding="utf-8"))
    check_fin(fin, assemble.V80, sha((HERE/"fin_check.py").read_bytes()))
    if args.raw:
        check(re.fullmatch("[A-Za-z0-9_-]+", args.raw), "Unexpected local inventory tag")
        folder = LOCAL / args.raw
        check(folder.resolve() == folder, "Use a local folder")
        files = describe(folder)
        if args.write:
            check(DEST.resolve() == DEST and not DEST.exists(), "Keep existing evidence")
            check(fin["blender"] == json.loads(files["summary.json"])["blender"], "Fin version differs")
            DEST.mkdir()
            (DEST/"fin.json").write_bytes(fin_file.read_bytes())
            for name, raw in files.items():
                (DEST/name).write_bytes(raw)
        for name, raw in files.items():
            if name != "summary.json":
                check(raw == (DEST/name).read_bytes(), "Table changed: " + name)
    log = json.loads((DEST/"summary.json").read_text(encoding="utf-8"))
    check(log["source"] == assemble.V80 and log["approval"] == assemble.APPROVAL, "Wrong source record")
    check(log["scripts"] == {f: sha((HERE/f).read_bytes()) for f in SCRIPTS}, "Capture scripts changed")
    check(log["files"] == {f: sha((DEST/f).read_bytes()) for f in TABLES}, "Published tables changed")
    if args.raw:
        fresh = json.loads(files["summary.json"])
        # A fresh save may have a different file hash. Compare the actual table contents and counts.
        fresh["assembled"] = log["assembled"]
        check(fresh == log, "Fresh inventory differs")
    check(fin["blender"] == log["blender"], "Fin test version differs")
    print("Verified V80 and Phase 7 worksheet files. Runtime bindings remain unverified.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, TypeError, ValueError) as exc:
        sys.exit(f"Material review stopped: {exc}")
