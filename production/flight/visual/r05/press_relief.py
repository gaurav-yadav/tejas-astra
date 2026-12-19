"""Offline checkpoint 05 relief plates for the checkpoint 04 C artwork.

Run from the project root with the project Python and Pillow. The five L
images contain shallow artist height only. 128 is the unwrought surface.
The original panel paths are replayed by method from paint.py. Checkpoint
04 press.py changed the printed graphics and retained these structural paths.
"""

import ast
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter


NEUTRAL = 128
AA = 2  # Same projection and supersampling as paint.Plate.
PARENT = "1b186135099876708b4b5220feaf7a237e649972f5c8bc946ef664f00a061c82"
SOURCE_SHA = "593576e9eebce61c6b2864d200b18015dcbaa9f980450c1f078b0b581c1c44e4"
PRESS_SHA = "0385578f627a30cb00eb0034cd17c4092dd12cdb7737df331b62c26f06dcbb40"
LAYOUT_SHA = "07cb18d9ea3dc1dc07ed13fd210b150ceb5cf6918b3a9d56ecc1b00d17028b7d"
SCAN_SHA = "c18146f9bd52420125de18ef69db95e7c0bcc7d6481bf674e03218cfc026b823"
PLATE_SHA = {
    "Fuselage": "ef108ee6ec1767ec1d14dad3fa3f892cca554c721043aff360fb0bccbd48334b",
    "Cheeks": "fbc696b05ca21328ed584b9e46f97497e76aeb8cbc71d01f9bd200e7168c67a6",
    "Fin": "52df58a540d10ebe8aa5864ea4c9169ca35e21590b0196b85a1abe19bc98fe69",
    "Wings": "6896ba17c1137cc85b5c6a2d4a75bd0495a65ce75af84e900dafff8f91a4faec",
    "Deck": "4bc77f57a5d696a412816ffbed53b7a0cf7700f5fc2cd230feb347a912123940",
}

# Editable height excursions in 8-bit units: seam drop, hatch drop, head rise.
# V08/V09 support quiet cheek/forebody/aft joins and small fasteners. M and
# A/D support restrained wing breaks and sparing detail on the fin. The
# inherited deck (particularly its underside) is an illustrative layout.
PROFILES = {
    "Fuselage": (20, 18, 10),
    "Cheeks": (17, 16, 9),
    "Fin": (14, 13, 8),
    "Wings": (14, 12, 8),
    "Deck": (12, 11, 7),
}

# Union the captured paint UV footprints to keep unmapped texels neutral.
# The pre-04 scan has no separate Spine, FinBase or Lip polygons. Only their
# coincident, scanned coverage receives relief. No extrapolation into margins.
COVERAGE = {
    "Fuselage": (("Body",), {"M_TJ_Airframe"}),
    "Cheeks": (("Cheek_L", "Cheek_R"), {"M_TJ_Shoulders"}),
    "Fin": (("Fin", "FinRear"), {"M_TJ_FinPaint", "M_TJ_Rudder"}),
    "Wings": (
        ("Wing_L", "Wing_R", "InnerEdge_L", "InnerEdge_R", "OuterEdge_L", "OuterEdge_R"),
        {"M_TJ_Delta", "M_TJ_EdgePanels"},
    ),
    "Deck": (("Body",), {"M_TJ_Airframe"}),
}


def verified(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected input version: {path}")
    return data


def coverage_mask(name, size, records):
    """Rasterize the recorded UV faces, independently of printed artwork."""
    width, height = size
    objects, materials = COVERAGE[name]
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for object_name in objects:
        record = records[object_name]
        faces, slots = record["faces"], record["slots"]
        indices = record["material"]
        points = record["uv"]["UV_" + name]
        if len(indices) != len(faces) or len(points) != sum(map(len, faces)):
            raise ValueError(f"Unexpected UV loop record: {object_name}")
        cursor = 0
        for face, slot in zip(faces, indices):
            coords = points[cursor:cursor + len(face)]
            cursor += len(face)
            if slots[slot] not in materials:
                continue
            parked = [u == -1.0 and v == -1.0 for u, v in coords]
            if all(parked):
                continue
            if any(parked):
                raise ValueError(f"Partially parked UV face: {object_name}")
            draw.polygon(
                [(round(u * width - .5), round((1 - v) * height - .5))
                 for u, v in coords],
                fill=255,
            )
    if mask.getbbox() is None:
        raise ValueError(f"No recorded coverage for {name}")
    # Ease the last texel of each island to neutral, avoiding a sharp height
    # step at the silhouette and any spill outside the recorded footprint.
    inside = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6))
    return ImageChops.multiply(mask, inside)


class ReliefPlate:
    """The structural subset of paint.Plate, with one isolated row at a time."""

    def __init__(self, name, width, x0, x1, y0, height, rows=2, reflect=True,
                 *, layout, records, result):
        self.name, self.width, self.height = name, width, height
        self.x0, self.y0, self.reflect = x0, y0, reflect
        self.scale = width * AA / (x1 - x0)
        self.rows = rows
        expected = dict(width=width, height=height * rows, x0=x0, x1=x1, y0=y0,
                        y1=y0 + height * AA / self.scale, rows=rows, reflected=reflect)
        if expected != layout or rows != 2:
            raise ValueError(f"Unexpected layout for {name}")
        self.seam_drop, self.hatch_drop, self.head_rise = PROFILES[name]
        self.records, self.result = records, result
        self.image = Image.new("L", (width, height * rows), NEUTRAL)
        self.row_image = None
        self.side = None
        self.completed = set()

    def flush(self):
        if self.row_image is None:
            return
        # A small symmetric falloff, then box averaging. No painted offset
        # highlight, overshoot or cast-shadow information enters the height.
        softened = self.row_image.filter(ImageFilter.GaussianBlur(.6))
        row = softened.resize((self.width, self.height), Image.Resampling.BOX)
        self.image.paste(row, (0, self.row * self.height))
        self.completed.add(self.side)
        self.row_image = None

    def set(self, side):
        if side not in (-1, 1):
            raise ValueError(f"Unrecognized plate side: {side}")
        if side == self.side:
            return self
        self.flush()
        if side in self.completed:
            raise ValueError("The drawing revisited a completed row")
        self.side = side
        self.row = int(side > 0)
        self.reflect_row = int(self.reflect and side > 0)
        self.sign = -1 if self.reflect_row else 1
        self.row_image = Image.new("L", (self.width * AA, self.height * AA), NEUTRAL)
        self.draw = ImageDraw.Draw(self.row_image)
        return self

    def px(self, x, y):
        return (
            round(self.reflect_row * AA * self.width + self.sign * (x - self.x0) * self.scale),
            round(AA * self.height - (y - self.y0) * self.scale),
        )

    def frame(self, x, y, w, h):
        u, v = self.px(x, y)
        a, b = (max(.6, length * self.scale * .5) for length in (w, h))
        return round(u - a), round(v - b), round(u + a), round(v + b)

    def seam(self, xy, lw=.003, bright=True):
        # Same centreline and width as the structural ink stroke.
        self.draw.line([self.px(x, y) for x, y in xy], fill=NEUTRAL - self.seam_drop,
                       width=max(1, round(lw * self.scale)), joint="curve")

    def bolts(self, a, b, num, r=.0038, col=None):
        for i in range(num):
            t = i / max(num - 1, 1)
            x = a[0] + t * (b[0] - a[0])
            y = a[1] + t * (b[1] - a[1])
            self.draw.ellipse(self.frame(x, y, 2 * r, 2 * r),
                              fill=NEUTRAL + self.head_rise)

    def hatch(self, x, y, w, h, r=.025, low=False):
        # Recess only the perimeter. The original centred fastener pattern
        # remains shallow, and the access panel face stays at neutral height.
        drop = self.hatch_drop - (2 if low else 0)
        self.draw.rounded_rectangle(self.frame(x, y, w, h),
                                    radius=round(self.scale * r),
                                    outline=NEUTRAL - drop,
                                    width=max(1, round(.0027 * self.scale)))
        if min(w, h) > .079:
            for side in (-1, 1):
                z = y + side * (h * .5 - .011)
                self.bolts((x - w * .42, z), (x + w * .42, z),
                           max(2, round(w / .094)), .0028)

    def save(self):
        # In the replay this just finishes an in-memory image.
        self.flush()
        if self.completed != {-1, 1} or self.name in self.result:
            raise ValueError(f"Incomplete or duplicate plate: {self.name}")
        mask = coverage_mask(self.name, self.image.size, self.records)
        neutral = Image.new("L", self.image.size, NEUTRAL)
        self.result[self.name] = Image.composite(self.image, neutral, mask)


DRAW_FUNCTIONS = ("sides", "vertical", "planes", "dorsal")
STRUCTURAL_METHODS = {"set", "seam", "hatch", "bolts", "save"}


def structural_body(body):
    """Retain coordinate assignments, control flow and explicit panel methods."""
    kept = []
    for stmt in body:
        if isinstance(stmt, ast.Expr):
            call = stmt.value
            if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                    and isinstance(call.func.value, ast.Name)
                    and call.func.value.id == "p" and call.func.attr in STRUCTURAL_METHODS):
                kept.append(stmt)
        elif isinstance(stmt, ast.Assign):
            kept.append(stmt)
        elif isinstance(stmt, (ast.For, ast.If)):
            stmt.body = structural_body(stmt.body)
            stmt.orelse = structural_body(stmt.orelse)
            if stmt.body or stmt.orelse:
                if not stmt.body:
                    stmt.body = [ast.Pass()]
                kept.append(stmt)
        else:
            raise ValueError(f"Unexpected drawing statement: {type(stmt).__name__}")
    return kept


def replay_paths(source, plate_factory):
    # Only these four hash-pinned function bodies are compiled. Importing
    # paint.py or press.py would run their module-level artwork setup.
    tree = ast.parse(source, filename="production/assembly/paint.py")
    definitions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    functions = [definitions[name] for name in DRAW_FUNCTIONS]
    for function in functions:
        function.body = structural_body(function.body)
    reduced = ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[]))
    scope = {"Plate": plate_factory, "__builtins__": {"enumerate": enumerate}}
    exec(compile(reduced, "relief panel paths", "exec"), scope)
    for name in DRAW_FUNCTIONS:
        scope[name]()


def main():
    root = Path.cwd()
    old = root / ".research/consolidate-17/art"
    previous = root / ".research/mac-visual-r04"
    destination = root / ".research/mac-visual-r05/art"
    paths = {name: destination / (name + ".png") for name in PLATE_SHA}
    for path in paths.values():
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)

    study = json.loads((previous / "work/c/study.json").read_text())
    if study["sha256"] != PARENT:
        raise ValueError("Expected the checkpoint 04 C study")
    source = verified(root / "production/assembly/paint.py", SOURCE_SHA)
    verified(root / "production/flight/visual/r04/press.py", PRESS_SHA)
    layout = json.loads(verified(old / "layout.json", LAYOUT_SHA))["plates"]
    records = json.loads(verified(previous / "art.json", SCAN_SHA))["objects"]
    for name, expected in PLATE_SHA.items():
        if name != "Deck" and study["new_data_maps"]["TJ • V04 • " + name] != expected:
            raise ValueError(f"Unexpected C artwork record for {name}")
        original = (old if name == "Deck" else previous / "art") / (name + ".png")
        verified(original, expected)
        with Image.open(original) as plate:
            if plate.size != (layout[name]["width"], layout[name]["height"]):
                raise ValueError(f"Unexpected artwork size: {name}")

    result = {}

    def plate_factory(name, *args):
        return ReliefPlate(name, *args, layout=layout[name], records=records, result=result)

    replay_paths(source, plate_factory)
    if result.keys() != paths.keys():
        raise ValueError("Unexpected relief plate set")
    for name, plate in result.items():
        lo, hi = plate.getextrema()
        if plate.mode != "L" or plate.size != (layout[name]["width"], layout[name]["height"]):
            raise ValueError(f"Unexpected relief format: {name}")
        if not (NEUTRAL - max(PROFILES[name]) <= lo < NEUTRAL < hi <= NEUTRAL + PROFILES[name][2]):
            raise ValueError(f"Unexpected relief range: {name} [{lo}, {hi}]")

    destination.mkdir(parents=True, exist_ok=True)
    for name, path in paths.items():
        plate = result[name]
        # Exclusive creation also protects a file appearing after preflight.
        with path.open("xb") as file:
            plate.save(file, format="PNG", compress_level=5)
        print(f"{path.name}: {plate.width} x {plate.height}, L, {plate.getextrema()}")


if __name__ == "__main__":
    main()
