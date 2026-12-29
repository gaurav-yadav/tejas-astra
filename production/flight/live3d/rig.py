"""Visual pose sampler. No physics, simulator arguments or new hinge locations."""
import json
import re
import sys
from hashlib import sha256
from math import isfinite, tau
from pathlib import Path

import bpy

V80 = "09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd"
KEYS = "pitch roll yaw steer throttle brake trim gearTravel canopyTravel airbrakeTravel light".split()
REST = dict.fromkeys(KEYS, 0.0)


def checked(data):
    out = {}
    for k in KEYS:
        v = data[k]
        lo = -1 if k in {"pitch", "roll", "yaw", "steer", "trim"} else 0
        if type(v) not in (int, float) or not isfinite(v) or not lo <= v <= 1:
            raise ValueError("Bad visual input: " + k)
        out[k] = v
    return out


def check_copy():
    path = Path(bpy.data.filepath).resolve()
    root = Path(__file__).resolve().parents[3]
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    registry = Path(__file__).resolve().parents[1] / 'studio/aircraft.json'
    releases = json.loads(registry.read_text(encoding='utf8'))
    for key, folder in releases.items():
        if not (key.startswith('V') and 3 <= len(key) <= 4 and key[1:].isdigit()
                and folder.startswith('cockpit-') and len(folder)==10 and folder[8:].isdigit()):
            raise RuntimeError('Invalid Studio release')
    revision = path.name.removesuffix("-live.blend")
    # Match prepare.mjs even for unknown revisions. Never silently show the V80 copy.
    requested = any(re.match(r"^--v(?:$|[0-9=.-])", arg, re.I) for arg in args)
    if revision in releases or requested:
        if revision not in releases:
            raise RuntimeError("Studio aircraft does not match the requested revision.")
        flag = "--" + revision.lower()
        original = root / f"production/art/Tejas-Mk1/Tejas-Mk1-{revision}.blend"
        manifest = root / "production/evidence" / releases[revision] / "manifest.json"
        if (args[1:] not in (["--studio", flag], ["--studio", flag, "--observe"])
                or path != Path(args[0]) / f"{revision}-live.blend"
                or path.parent.parent != root / ".research/phase5"
                or not path.parent.name.startswith("session-")
                or any(p.resolve() != p or not p.is_file() or p.stat().st_nlink != 1
                       for p in (Path(bpy.data.filepath), original, manifest))
                or path.samefile(original) or path.samefile(root / "Tejas-Mk1.blend")):
            raise RuntimeError(f"Expected an isolated {revision} Studio copy.")
        expected = json.loads(manifest.read_text())["aircraft_sha256"]
        if not (sha256(path.read_bytes()).hexdigest() == expected == sha256(original.read_bytes()).hexdigest()):
            raise RuntimeError(f"{revision} aircraft or copy differs from the {releases[revision]} manifest.")
        return path
    if (path.name != "V80-live.blend" or not any(path.is_relative_to(root / ".research" / p)
            for p in ("phase4","phase5"))
            or path.samefile(root / "Tejas-Mk1.blend") or sha256(path.read_bytes()).hexdigest() != V80):
        raise RuntimeError("Expected an isolated, byte-identical V80 preview copy.")
    return path


def curves(obj):
    animation = obj.animation_data
    action = animation.action
    bag = action.layers[0].strips[0].channelbag(animation.action_slot)
    assert bag and not animation.nla_tracks
    # Preserve the actions in memory. Scrubbing the source timeline must not
    # overwrite independent control positions during the preview.
    action.use_fake_user = True
    animation.action = None
    return action.name[6:], list(bag.fcurves)


def clamp(v):
    return max(-1, min(1, v))


class Rig:
    def __init__(self):
        self.path = check_copy()
        self.scene = bpy.context.scene
        self.scene.frame_set(241)
        # The V80 runway backdrop would hide the underside when orbiting.
        for obj in self.scene.objects:
            if obj.name.startswith("Backdrop ·") or obj.name == "Studio • matte sweep":
                obj.hide_render = True
                obj.hide_set(True)
        self.objects = {}
        self.channels = []
        self.lens = bpy.data.materials["M_TJ_Lens"]
        self.lens_rest = self.lens.diffuse_color[:]
        for obj in self.scene.objects:
            ad = obj.animation_data
            if not ad or not ad.action or not ad.action.name.startswith("AN_TJ_"):
                continue
            name, group = curves(obj)
            self.objects[obj.name] = obj
            for f in group:
                self.channels.append((name, obj, f.data_path, f.array_index, f))
        assert len(self.objects) == 26, sorted(self.objects)
        name, group = curves(self.lens.node_tree)
        assert name == "Lens" and len(group) == 1
        self.glow = group[0]
        self.socket = self.lens.node_tree.path_resolve(self.glow.data_path.rsplit(".", 1)[0])
        self.apply(REST)

    def apply(self, state, spin=0):
        data = checked(state)
        # Select positions within the existing art sweeps. The trim influence
        # and simultaneous input blend are illustrative, not a control law.
        pitch = data["pitch"] + .2 * data["trim"]
        sides = {"L": clamp(pitch - data["roll"]), "R": clamp(pitch + data["roll"])}
        travel = data["gearTravel"]
        gear = 241 + 96 * travel
        for name, obj, path, i, curve in self.channels:
            frame = gear
            if name == "SurfaceReview_Fin":
                frame = 397 - 24 * data["yaw"]
            elif name.startswith("SurfaceReview_"):
                frame = 397 + 24 * sides[name[-1]]
            elif name == "NoseTurn" and path == "rotation_euler":
                frame = 169 + 12 * data["steer"] * max(0, 1 - 8 * travel)
            elif name == "Canopy":
                frame = 25 + 48 * data["canopyTravel"]
            elif name.startswith("AirBrake_"):
                frame = 577 + 24 * data["airbrakeTravel"]
            elif name.startswith("Roll_") and path == "rotation_euler":
                # Manual animation-loop test only. No speed source in the bench.
                getattr(obj, path)[i] = tau * spin
                continue
            elif name == "Settle":
                frame = 241  # Unloaded review pose, fixed reference for movement checks.
            getattr(obj, path)[i] = curve.evaluate(frame)
        self.socket.default_value = self.glow.evaluate(115 if data["light"] else 1)
        self.lens.diffuse_color = (1, .63, .06, 1) if data["light"] else self.lens_rest
        self.state = data
        bpy.context.view_layer.update()

    def metrics(self):
        def relative(name):
            obj = self.objects[name]
            return [round(c, 7) for row in obj.matrix_world for c in row]
        return {"transforms": {name:relative(name) for name in self.objects},
                "lamp":round(self.socket.default_value, 5)}
