"""V47 nosegear • original wheel-face data, port then starboard.

Local visual guides in References/Mk1-fZs1dI_lHNo/detail:
f01134.jpg (00:47.297) shows uneven grey around the centre and a mostly
pale outer band. f01502.jpg (01:02.646) supports that separation in motion.
References/Exterior-25/IAF-Singapore-5017.jpg supports a light starboard
face at distance. Moderate confidence in the broad contrast only. Lighting
and blur obscure individual stains. Lower dish deposits, rubbed patches
and fine nicks are provisional art choices, independently placed per side.

Frame 1 art coordinates in mm, 232 mm per 512 px square (~0.453 mm/px).
Use as raw data. Limit albedo to 99..147 / 128, roughness offset to
-16..23 / 255 and height to 120..132. The model supplies the groove and
all relief shading. Outside the painted face all channels return to 128.
"""

import numpy as np
from PIL import Image


def wheel_face(port):
    axis = (np.arange(512) + 0.5) * (232 / 512) - 116
    x, z = np.meshgrid(axis, -axis)
    radius = np.hypot(x, z)
    rng = np.random.default_rng(4711 if port else 4729)

    def field(size):
        # Vary the margins of local deposits without graining clean paint.
        samples = rng.uniform(-1, 1, (size, size)).astype(np.float32)
        return np.asarray(Image.fromarray(samples).resize(
            radius.shape, Image.Resampling.BICUBIC))

    broad = field(19)
    flecks = field(93)
    worn_radius = radius + 1.5 * broad + 0.45 * flecks

    def fade(start, end):
        t = np.clip((worn_radius - start) / (end - start), 0, 1)
        return t * t * (3 - 2 * t)

    def dab(cx, cz, length, width, degrees):
        angle = np.deg2rad(degrees)
        c, s = np.cos(angle), np.sin(angle)
        along = (x - cx) * c + (z - cz) * s
        across = (z - cz) * c - (x - cx) * s
        return np.exp(-((along / length) ** 2 + (across / width) ** 2))

    # Off-centre wipes cross only parts of the dish and rim. Widths are
    # Gaussian falloff distances, so neighbouring impressions blend gently.
    if port:
        dirt = (dab(-21, -53, 25, 10, -18)
                + 0.65 * dab(-49, -17, 15, 7, -62)
                + 0.38 * dab(47, -36, 19, 6, 58))
        rub = dab(58, -59, 30, 9, 41) + dab(-78, 22, 19, 7, 67)
        haze = dab(-36, 82, 18, 5, 19) + dab(4, -78, 24, 6, -7)
        marks = [(-42, 73, 26), (62, -52, 35), (-18, -63, -8),
                 (11, -29, 12), (85, 16, -73)]
    else:
        dirt = (0.86 * dab(32, -48, 21, 11, 28)
                + 0.56 * dab(5, -62, 13, 5, 8)
                + 0.45 * dab(-53, 20, 18, 8, 79))
        rub = dab(-54, -66, 23, 8, -34) + dab(33, 76, 16, 9, -13)
        haze = dab(77, -26, 18, 6, 63) + dab(-69, -38, 14, 7, -37)
        marks = [(26, 84, -33), (-66, -50, -40), (43, -35, 62),
                 (-24, 4, 75)]

    dish = fade(38, 49) * (1 - fade(65, 75))
    rim = fade(68, 76)
    cap = 1 - fade(35, 46)
    dust = (dirt * (0.32 + 0.68 * dish) + 0.41 * rim * haze
            + 0.24 * cap * dab(-8, -21, 23, 14, -24))
    dust *= np.clip(1 + 0.48 * broad + 0.26 * flecks, 0, 1.45)
    polish = rub * rim * (1 + 0.32 * broad + 0.24 * flecks)

    nicks = np.zeros_like(radius)
    for cx, cz, angle in marks:
        # Short feathered scuffs with gaps and a few nearby dust pits.
        scratch = dab(cx, cz, rng.uniform(2, 5), 0.54, angle)
        nicks += scratch * np.clip(0.74 + 1.4 * flecks, 0, 1)
        for _ in range(rng.integers(2, 6)):
            dx, dz = rng.normal(0, 2.4, 2)
            nicks += rng.uniform(0.35, 0.88) * dab(cx + dx, cz + dz, 0.7, 0.59, angle)

    # Some of the old paint texture was lost when replacing the little
    # dark circles with the continuous plate. Add a quieter surface to
    # the exposed paint than to the stained dish and cool metallic centre.
    arc=np.arctan2(z,x)
    tint=(6.5*field(27)+6.*field(52)+4.*field(134)+2.4*field(278))
    # Broken wipes on the shoulder of the rolled lip and down into the bowl.
    fade_out=fade(98,106)
    dust_edge=np.exp(-((worn_radius-96.)/2.25)**2)
    stain_in=np.exp(-((worn_radius-72.)/2.6)**2)
    shoulder=np.exp(-((worn_radius-80.)/6.5)**2)
    wipes=np.clip(.22-.23*np.cos(arc*4+1.5)+.46*broad+.33*flecks,0,1.)
    pick=np.clip(.4-.14*np.sin(3*arc-.7)+.46*broad-.4*flecks,0.,1.)
    wall=(10*stain_in+13*dust_edge+5*shoulder)*wipes
    streaks=(8*np.exp(-((worn_radius-91.)/2.)**2)+3.7*shoulder)*pick
    dust*=1.75
    albedo = np.clip((tint*(1.08-.44*rim)+streaks-wall-12*dust
                      +7*polish-8*nicks),-29,19)
    roughness=np.clip(-tint*.69+14*dust-10*polish+8*nicks+wall*.65,-16,23)
    height=np.clip(tint*.16-7*nicks+flecks*.52,-8,4)
    coverage=1-fade_out
    offsets = np.stack((albedo, roughness, height), axis=-1)
    return np.rint(128 + coverage[..., None] * offsets).astype(np.uint8)


if __name__ == "__main__":
    sheet = np.concatenate((wheel_face(port=True), wheel_face(port=False)), axis=1)
    Image.fromarray(sheet).save(".research/mk1-exterior/art/V47-nose.png")
