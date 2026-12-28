"""Synthetic top-down display packet and independent bottom-up Blender readback checks."""
from hashlib import sha256

import numpy as np

# Studio order. Coordinates are (top, left, size) in the transmitted atlas.
BOXES = {
    'left': (0, 0, 256), 'centre': (256, 0, 256), 'right': (512, 0, 256),
    'standby': (768, 0, 128), 'status': (768, 128, 128), 'engine': (896, 0, 128),
    'hud': (1024, 0, 256),
}


def atlas(state=0, *, only=None):
    """Return a uint8 RGBA packet. With only='status', all other tiles stay at state 0."""
    if type(state) is not int or state not in (0, 1) or (only is not None and only not in BOXES):
        raise ValueError('Use state 0 or 1 and a known pane name')
    packet = np.zeros((1280, 256, 4), dtype=np.uint8)
    for index, (name, (top, left, n)) in enumerate(BOXES.items()):
        tile = packet[top:top+n, left:left+n]
        phase = state if only is None or name == only else 0
        y, x = np.indices((n, n), dtype=np.int32)
        # Independent channel ramps reveal axis flips, transposes and channel swaps.
        tile[..., 0] = (x + 31*index + 71*phase) % 256
        tile[..., 1] = (3*y + 17*index + 43*phase) % 256
        tile[..., 2] = (5*x + 7*y + 23*index + 109*phase) % 256
        if name == 'hud':
            band = (x + 2*y + 13*phase) % 37
            tile[..., 3] = np.where(band < 3, 255, np.where(band < 7+6*phase, 96, 0))
            tile[tile[..., 3] == 0] = 0
        else:
            # The six ordinary Blender images must force opaque alpha.
            tile[..., 3] = (x + 2*y + 11*index) % 256
    return packet


def validate(packet, faces, hud):
    """Check all RGBA samples. Pass six float readbacks in Studio.faces order plus HUD."""
    if not isinstance(packet, np.ndarray) or packet.dtype != np.uint8 or packet.shape != (1280,256,4):
        raise ValueError('Expected a uint8 atlas shaped (1280, 256, 4)')
    faces = list(faces)
    if len(faces) != 6:
        raise ValueError('Expected six display images before the HUD')
    hashes, worst, pixels = [], 0.0, 0
    for (name, (top, left, n)), array in zip(BOXES.items(), [*faces, hud]):
        actual = np.asarray(array)
        if actual.dtype.kind != 'f' or actual.shape not in ((n*n*4,), (n,n,4)):
            raise ValueError(f'{name} needs normalized float RGBA, flat or shaped ({n}, {n}, 4)')
        # Compare in atlas space so diagnostics use the same origin as the sender.
        observed = actual.reshape(n,n,4)[::-1]
        tile = packet[top:top+n, left:left+n]
        hashes.append(sha256(tile.tobytes()).hexdigest()[:16])
        expected = tile.astype(np.float64) / 255
        if name != 'hud':
            expected[..., 3] = 1
        delta = np.abs(observed - expected)
        bad = (~np.isfinite(delta)) | (delta > 2e-6)
        if bad.any():
            y, x, c = np.unravel_index(bad.argmax(), bad.shape)
            raise ValueError(f'{name} atlas ({left+x},{top+y}) {"RGBA"[c]} '
                             f'expected {expected[y,x,c]:.7g}, got {observed[y,x,c]:.7g}')
        worst = max(worst, float(delta.max()))
        pixels += n*n
    return dict(faces=hashes[:6], hud=hashes[6], marks=int(np.count_nonzero(packet[1024:,:,3])),
                maxError=worst, pixels=pixels)
