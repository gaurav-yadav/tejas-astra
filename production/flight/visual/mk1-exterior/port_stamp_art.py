"""V42 port shoulder. Original tone, roughness and relief deltas for the body.

Local Mk1-fZs1dI_lHNo views 0290/0291 guide the aft outline and contact.
0053, 0098 and f02364 suggest the ink grouping. Stroke breaks, corner
curvature and finish are provisional. All coordinates belong to the game UV.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


OUTPUT = Path(__file__).resolve().parents[4] / ".research/mk1-exterior/art/V42-stamp.png"
SIZE = (2048, 1024)
NEUTRAL = (168, 128, 128)
SCALE = 2000


def chart(x, z):
    return round((x - 1.391) * SCALE), round((2.692 - z) * SCALE)


def ink_mask(width, height):
    """Small bolt and four rows of broken impressions, relative to the red centre."""
    scale = 4
    mask = Image.new("L", (width * scale, height * scale))
    draw = ImageDraw.Draw(mask)

    def point(x, y):
        return round((x + 160) * scale), round((y + 250) * scale)

    bolt = [(70, -241), (49, -241), (39, -221), (47, -222),
            (29, -196), (63, -224), (53, -224)]
    draw.polygon([point(x, y) for x, y in bolt], fill=255)

    # Deliberately abstract fragments. The top line sits beside the bolt.
    rows = [
        (-220, 6, [(-121, -96), (-92, -63), (-55, -43), (-39, -5), (1, 25)]),
        (-198, 8, [(-115, -82), (-77, -57), (-49, -19), (-16, 8), (13, 29)]),
        (-174, 10, [(-119, -88), (-84, -67), (-61, -24), (-17, 9), (14, 53), (59, 84)]),
        (-151, 8, [(-42, -27), (-23, -4), (1, 10)]),
    ]
    for y, thickness, segments in rows:
        for index, (left, right) in enumerate(segments):
            top = y + index % 2
            bottom = top + thickness - index % 3
            corners = [point(left, top), point(right, top),
                       point(right, bottom), point(left + 1, bottom)]
            draw.polygon(corners, fill=161 + 17 * (index % 4))
            # Ragged vertical breaks keep the distant rows from becoming
            # a stack of parallel panel lines in a close camera.
            step = 5 + (index % 2)
            for char in range(left + step - 1, right, step):
                let = (index + char * 7 + y) % 5
                if char < right - 1:
                    draw.rectangle([point(char, top), point(char + 1, bottom)], fill=0)
                if let in (0, 2):
                    draw.rectangle([point(char - 2, top - 1), point(char - 1, top + 2)], fill=0)
                elif let in (1, 4):
                    draw.rectangle([point(char - 3, bottom - 3), point(char - 2, bottom + 1)], fill=12)
    return np.asarray(mask.resize((width, height), Image.Resampling.LANCZOS),
                      dtype=np.float32) / 255


def falloff(distance, width):
    """Smooth finite support keeps untouched paint exactly neutral."""
    t = np.clip(1 - np.abs(distance) / width, 0, 1)
    return t * t * (3 - 2 * t)


def patch(result, centre, bounds):
    """Return pixel centres and a writable view into the local chart."""
    cx, cy = chart(*centre)
    left, top, right, bottom = bounds
    y, x = np.ogrid[top:bottom, left:right]
    region = result[cy + top:cy + bottom, cx + left:cx + right]
    return x.astype(np.float32) + 0.5, y.astype(np.float32) + 0.5, region


def sheet():
    result = np.full((SIZE[1], SIZE[0], 3), NEUTRAL, dtype=np.uint8)
    x, y, stamp = patch(result, (1.758, 2.312), (-160, -250, 160, 136))
    ink = ink_mask(x.size, y.size)

    # Keep the ellipse clear for the separate raised piece. A narrow scuff
    # follows its edge, fading to a softer rub below and slightly aft.
    edge = (np.hypot(x / 93, y / 86) - 1) * 90
    contact = falloff(edge - 1.8, 3.7) * np.clip(0.72 + y / 220 - x / 400, 0.22, 1)
    rub = falloff(edge, 17) * (0.5 + 0.45 * np.sin(x / 33 + y / 24))
    rub += falloff((x + 21) / 68, 1) * falloff(y - 87, 43)
    outside = np.clip(edge, 0, 1)
    contact *= outside
    rub *= outside
    stamp[..., 0] = np.rint(168 - 136 * ink - 43 * contact - 10 * rub)
    stamp[..., 1] = np.rint(128 + 19 * ink + 10 * contact + 7 * rub)
    stamp[..., 2] = np.rint(128 + 5 * ink - 14 * contact)

    # Rounded access seam. Vary its strength along the perimeter and leave
    # the enclosed paint neutral. Two pinpoints break the forward curve.
    x, y, panel = patch(result, (1.548, 2.324), (-166, -120, 166, 120))
    dx = np.maximum(np.abs(x) - 78, 0)
    dy = np.maximum(np.abs(y) - 46, 0)
    distance = np.hypot(dx, dy * 72 / 58) - 72
    seam = falloff(distance, 4.1)
    strength = 0.77 + 0.15 * np.sin(x / 43 + y / 65) - 0.08 * np.cos(y / 31)
    lip = falloff(distance - 4, 2.6)
    dot = falloff(np.hypot(x - 126, y + 75), 9) + falloff(np.hypot(x - 132, y - 5), 7)
    fleck = falloff(np.hypot(x - 125, y + 75), 5) + falloff(np.hypot(x - 131, y - 5), 3)
    panel[..., 0] = np.rint(168 - 53 * seam * strength + 10 * lip - 40 * dot + 95 * fleck)
    panel[..., 1] = np.rint(128 + 12 * seam - 5 * lip - 21 * dot)
    panel[..., 2] = np.rint(128 - 45 * seam + 10 * lip - 12 * dot + 6 * fleck)
    return Image.fromarray(result)


if __name__ == "__main__":
    sheet().save(OUTPUT, compress_level=8)
