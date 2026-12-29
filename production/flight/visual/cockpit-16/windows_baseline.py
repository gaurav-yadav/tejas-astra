"""Read-only Mac corroboration of the original Phase 7 R3 visual evidence.

The pin covers module-relative Lua (UTF-8 with LF), opaque EDMs, Textures/
with case-folded relative names, and the five cockpit/ JPEGs. Manifest rows
are sorted by slash path and encoded as UTF-8 path, tab, hex SHA-256, LF.
"""

import hashlib
import json
from pathlib import Path, PureWindowsPath
import re


MODULE = "production/flight/windows/phase7/Mods/aircraft/TejasV80"
SCRIPTS = "Cockpit/Scripts/"
R3_SHA256 = "de4eb0ef2d51047102a9e01192e36a34de510dbb672fc09535a83a7f1d29ffa8"
SHOTS = {"pilot": "01-forward.jpg", "left": "02-left.jpg", "right": "03-right.jpg",
         "instruments": "04-instruments.jpg", "lap": "05-stick.jpg"}


def _local(path):
    if path.resolve(strict=True) != path:
        raise ValueError(f"Redirected evidence path: {path}")
    return path


def _sha256(path):
    with _local(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _manifest(files):
    rows = "".join(f"{name}\t{files[name]}\n" for name in sorted(files))
    return hashlib.sha256(rows.encode()).hexdigest()


def collect(root):
    """Return JSON-ready evidence or fail on missing, changed or colliding inputs."""
    root = Path(root).resolve(strict=True)
    module = root / MODULE
    evidence = root / "production/evidence"
    lua = {}

    def source(name):
        text = _local(module / name).read_text(encoding="utf-8")  # universal newlines
        lua[name] = hashlib.sha256(text.encode()).hexdigest()
        return text

    source("Views.lua")
    source("entry.lua")
    source(SCRIPTS + "mainpanel_init.lua")
    source(SCRIPTS + "flight_data.lua")
    device = source(SCRIPTS + "device_init.lua")
    # Match the literal R3 indicator rows only. Never evaluate Lua.
    rows = re.findall(
        r'\{"ccIndicator",\s*path\s*\.\.\s*"([\w-]+\.lua)",\s*[\w.]+,\s*'
        r'\{\{"(TEJAS_\w+_CENTER)",\s*"(TEJAS_\w+_DOWN)",\s*"(TEJAS_\w+_RIGHT)"\}\}\}',
        device,
    )
    if len(rows) != 7 or device.count('"ccIndicator"') != 7:
        raise ValueError("Expected seven R3 visual indicator rows")
    indicators = []
    for name, *triplet in rows:
        source(SCRIPTS + name)
        indicators.append({"init": SCRIPTS + name, "triplet": triplet})
    config = source(SCRIPTS + "display_config.lua")
    clickable = source(SCRIPTS + "clickabledata.lua")
    refs = re.findall(r'\btest_connector\s*=\s*"(TEJAS_\w+)"', config)
    if len(refs) != 1 or "[display.test_connector]" not in clickable:
        raise ValueError("Missing or ambiguous R3 clickable reference")

    models = {name: _sha256(module / name) for name in
              ("Cockpit/Shapes/Cockpit_Tejas.edm", "Shapes/Tejas-Mk1.edm")}
    folder = _local(module / "Textures")
    textures = {}
    for path in folder.rglob("*"):
        if _local(path).is_file():
            key = path.relative_to(folder).as_posix().casefold()
            if key in textures:
                raise ValueError(f"Duplicate Windows texture path: {key}")
            textures[key] = _sha256(path)

    maps = json.loads(_local(evidence / "cockpit-14/manifest.json").read_text("utf-8"))["maps"]
    sheets = sorted(name for group in maps.values() for name in group)
    stems = {PureWindowsPath(name).stem.casefold() for name in sheets}
    if len(sheets) != 10 or len(stems) != 10:
        raise ValueError("Expected ten distinct V85 sheet basenames")
    collisions = sorted(stems.intersection(PureWindowsPath(p).stem for p in textures))
    if collisions:
        raise ValueError(f"R3 texture names overlap V85 sheets: {collisions}")

    c08 = json.loads(_local(evidence / "cockpit-08/captures.json").read_text("utf-8"))
    if c08["views"] != lua["Views.lua"]:
        raise ValueError("Views.lua disagrees with the C08 capture record")
    shots = {view: {"file": name, "sha256": _sha256(evidence / "dcs-v80-phase7-r3/cockpit" / name)}
             for view, name in SHOTS.items()}
    if shots != c08["r3"]:
        raise ValueError("R3 cockpit captures disagree with the C08 capture record")

    files = lua | models | {"Textures/" + name: digest for name, digest in textures.items()}
    files.update({"cockpit/" + shot["file"]: shot["sha256"] for shot in shots.values()})
    digest = _manifest(files)
    if digest != R3_SHA256:
        raise ValueError(f"Scoped R3 evidence changed, observed SHA-256 {digest}")
    return {
        "module": MODULE, "r3_manifest_sha256": digest,
        "lua_sha256_lf": lua, "edm_sha256": models,
        "textures": {"count": len(textures), "manifest_sha256": _manifest(textures)},
        "indicators": indicators, "clickable_reference": refs[0],
        "v85_sheets": sheets, "basename_collisions": collisions, "r3_captures": shots,
        "not_proven": "EDM connector presence or placement, V85 export, texture binding, "
                      "Windows installation, DCS rendering, click behavior or runtime acceptance.",
    }


if __name__ == "__main__":
    project = next(p for p in Path(__file__).resolve().parents if (p / "production/MASTER_PLAN.md").is_file())
    print(json.dumps(collect(project), indent=2, sort_keys=True))
