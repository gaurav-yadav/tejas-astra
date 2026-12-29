"""C09 seat textiles. Rows run from V=1 toward the rear of the seat."""

from hashlib import blake2s

import numpy as np
from PIL import Image


# sRGB yarn colour and matte roughness. Narrow trim shares the cushion dye.
_YARNS = {
    "olive": ((48, 50, 46), 208),
    "bolster": ((51, 52, 46), 205),
    "piping": ((64, 65, 58), 199),
    "binding": ((53, 54, 47), 204),
    "seam": ((34, 35, 32), 212),
    "clothdark": ((43, 44, 39), 216),
    "thread": ((76, 77, 66), 199),
    "webbing": ((57, 60, 59), 185),
    "webedge": ((51, 54, 53), 190),
    "webstitch": ((70, 72, 69), 193),
}


def _byte(field):
    return np.clip(np.rint(field), 0, 255).astype(np.uint8)


def sample(kind, tag, w, h):
    """Return RGB, roughness, height and metallic as independent byte arrays."""
    colour, matte = _YARNS[kind]
    seed = blake2s(f"C09/{kind}/{tag}".encode(), digest_size=8).digest()
    rng = np.random.default_rng(int.from_bytes(seed, "little"))
    if tag and tag.startswith('lap:'):
        colour = (65, 66, 57)
    shape = (h, w)

    def field(cols, rows):
        lattice = rng.standard_normal((rows, cols), dtype=np.float32)
        smooth = Image.fromarray(lattice).resize((w, h), Image.Resampling.BICUBIC)
        values = np.asarray(smooth)
        return values - values.mean()

    web = kind.startswith("web")
    face = kind in ("olive", "bolster", "webbing")
    x = np.arange(w, dtype=np.float32)[None, :] + .5
    y = np.arange(h, dtype=np.float32)[:, None] + .5
    # Let adjacent yarns wander together, with slower dye changes along them.
    nx, ny = max(3, w // 46), max(3, h // 46)
    wear = field(nx, ny) + .5 * field(nx * 4, ny * 4)
    dye = field(5, 7)
    warp = field(w // 2, ny)
    weft = field(nx, h // 2)
    u = x + .46 * field(nx, ny) + .13 * field(nx * 4, ny * 4)
    v = y + .42 * field(nx, ny) + .16 * field(nx * 4, ny * 4)
    pitch = 4.7 if web else 3.65
    across = np.cos((2 * np.pi / pitch) * u)
    along = np.cos((2 * np.pi / 4.3) * v)
    # Alternating crossings interrupt the two runs of thread.
    crossing = np.cos(np.pi * u / pitch) * np.cos(np.pi * v / 4.3)
    if web:
        weave = 1.12 * across + .28 * along + .54 * crossing + .55 * warp + .18 * weft
    else:
        weave = .48 * across + .48 * along + .42 * crossing + .66 * (warp + weft)
    if not face:
        weave *= .62

    if kind == "webbing":
        # Inset lockstitch rows follow the V axis, just inside the bound edges.
        edge = np.minimum(x, w - x)
        scale = max(.55, w / 240)
        distance = edge / scale - 12 + .33 * field(3, ny * 2)
        channel = np.exp(-.5 * (distance / 2.5) ** 2)
        left, right = rng.random(2)
        phase = y / (13 * scale) + np.where(x < w / 2, left, right)
        dash = np.clip(.6 + np.cos(2 * np.pi * phase), 0, 1)
        stitch = np.exp(-.5 * distance ** 2) * dash
        weave += 2.9 * stitch - 1.25 * channel - .95 * np.clip(1 - edge / (8 * scale), 0, 1)

    if tag == 'pan':
        # Tiny interrupted rows define paired stitched fields across the seat.
        # Convert the rounded crown's UV span back to approximate model offsets.
        a = (x/w - .5)*1104
        b = (1 - y/h - .572)*493
        panel = np.maximum(np.abs(np.abs(a)-74)-13.5, np.abs(b+36)-34)
        run = np.where(np.abs(np.abs(a)-74)-13.5 > np.abs(b+36)-34,b,a)
        dash = np.clip(.56 + .77*np.cos(run*1.43),0,1)
        seam = np.exp(-.5*(panel/1.19)**2)
        weave += 6.7*seam*dash - .86*np.exp(-.5*(panel/2.7)**2)
        wear -= .68*np.clip(.5-panel/3,0,1)
        centre = np.exp(-.5*(a/1.04)**2)
        wear -= .98*centre*np.clip((8-b)/4,0,1)
        # Short breaks at the forward roll link the piping and the padding.
        rolled = np.clip((b-75)/30,0,1)*np.clip((151-b)/25,0,1)
        weave += rolled*(1.98*np.exp(-((np.abs(a)-88)/2.2)**2)-1.6*np.exp(-((np.abs(a)-83)/2.8)**2))
    fibre = rng.standard_normal(shape, dtype=np.float32)
    value = (3.9 if face else 2.2) * wear + 3.2 * weave + 1.65 * fibre
    rgb = np.empty((*shape, 3), dtype=np.uint8)
    for i, tint in enumerate((1.15, .55, -1.05)):
        rgb[..., i] = _byte(colour[i] + value + tint * dye)
    roughness = _byte(matte - 4 * wear - 2.3 * weave + 5 * fibre)
    relief = 4.1 * weave + 1.7 * fibre
    height = _byte(128 + relief - relief.mean())
    return rgb, roughness, height, np.zeros(shape, dtype=np.uint8)
