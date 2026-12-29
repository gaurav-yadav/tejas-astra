"""V84 graphite console faces, applied before C08 gutter padding."""

import numpy as np


# Plate spans and control centres in the local frame of consoles._group.
# The final value is the footprint radius to keep the rub outside the base.
GROUPS = {
    "group:DISPLAY": (55, 39, [(x, y, 7) for x in (-17, 0, 17) for y in (3.8, -10.5)]),
    "group:LIGHT": (55, 22, [(-14, -.3, 7), (14, -.3, 7)]),
    "group:INTEGRAL": (30, 39, [(-7.4, 0, 6.85), (7.4, 0, 6.85)]),
    "group:LOCAL": (31, 18, [(x, -2, 4.6) for x in (-10, 0, 10)]),
}


def refine(kind, tag, maps, amount=1.0):
    """Polish exposed paint in short arcs, retaining the original print coverage."""
    colour, packed, light, height = (field.copy() for field in maps)
    result = colour, packed, light, height
    if kind != "black" or tag not in GROUPS or amount <= 0:
        return result

    width, length, controls = GROUPS[tag]
    rows, cols = light.shape
    v, u = np.indices(light.shape, dtype=np.float32)
    x = ((u + .5) / cols - .5) * width
    y = (.5 - (v + .5) / rows) * length
    # Follow the existing paint mottling. Average out the finest grain so a
    # reflection breaks into soft patches without extra speckle in the atlas.
    green = packed[..., 1]
    field = green.astype(np.float32) - 167
    for axis in (0, 1):
        lines = np.swapaxes(field, axis, 0)
        padded = np.pad(lines, ((3, 3), (0, 0)), mode="edge")
        weights = (1, 2, 3, 4, 3, 2, 1)
        filtered = sum(weight * padded[i:i + len(lines)] for i, weight in enumerate(weights))
        field = np.swapaxes(filtered / 16, axis, 0)
    variation = np.tanh(field / 10)
    contact = np.zeros_like(x)
    for i, (cx, cy, radius) in enumerate(controls):
        dx, dy = x - cx, y - cy
        distance = np.hypot(dx, dy)
        # Bias the sweep toward the seat, alternating the finger approach.
        side = .38 if i % 2 else -.54
        sweep = np.clip((dx * side - dy) / radius, 0, 1)
        arc = np.exp(-((distance - radius - 1.8) / 2.3) ** 2)
        contact = np.maximum(contact, arc * sweep)

    edge = np.minimum(width / 2 - abs(x), length / 2 - abs(y))
    lip = np.exp(-((edge - .65) / .38) ** 2) * np.maximum(0, variation)
    strength = np.clip(amount, 0, 1) * (light == 0)
    polish = strength * (contact * (.76 + .24 * variation) + .35 * lip)
    # Keep the atlas quantisation. Smooth high points under contact and
    # let the surrounding dry paint scatter a little more light.
    def shift(channel, delta, step):
        value = channel.astype(np.float32) + step * np.rint(delta / step)
        channel[:] = np.clip(value, 0, 255)

    shift(green, strength * 5 * variation - 23 * polish, 2)
    shift(colour, (3.6 * polish + 2 * strength * lip)[..., None], 2)
    shift(height, (128 - height.astype(np.float32)) * .48 * polish, 4)
    return result
