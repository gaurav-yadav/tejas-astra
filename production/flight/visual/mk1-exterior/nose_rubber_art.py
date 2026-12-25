"""V48 nosegear • original twin front tyre data for the offline art build.

Local visual guides: Mk1-fZs1dI_lHNo/detail/f01134.jpg (00:47.297),
Exterior-25/IAF-Singapore-5017.jpg and AFP-IAF-Yelahanka-20250213.jpg.
Dark walls and a faint pale rub beside the rim survive motion blur.
Patch shapes, grain and satin variation are provisional on both wheels.

Raw RGB = albedo factor R/128, roughness delta (G-128)/255, fine height
centred on 128. Alpha gates the two pale marks between rim and shoulder. PNG top half R, bottom half L. U starts at +X toward +Z.
"""

from pathlib import Path

import numpy as np
from PIL import Image


WIDTH = 1024
ROWS = 384
PROFILE = 301.975


def _tyre(seed):
    rng = np.random.default_rng(seed)
    u = (np.arange(WIDTH) + 0.5) / WIDTH
    distance = PROFILE * (1 - (np.arange(ROWS)[:, None] + 0.5) / ROWS)

    def field(columns, rows):
        """Smooth random lattice with periodic angular neighbours."""
        samples = rng.standard_normal((rows + 1, columns))
        x = u * columns
        y = distance * rows / PROFILE
        ix = x.astype(int)
        iy = y.astype(int)
        tx = x - ix
        ty = y - iy
        tx = tx * tx * (3 - 2 * tx)
        ty = ty * ty * (3 - 2 * ty)
        across = samples[:, ix] * (1 - tx) + samples[:, (ix + 1) % columns] * tx
        return across[iy[:, 0]] * (1 - ty) + across[iy[:, 0] + 1] * ty

    clouds = field(17, 10)
    mottling = field(56, 29)
    drag = field(39, 108)
    grain = field(414, 172)
    grit = rng.standard_normal((ROWS, WIDTH))
    profile = distance + 2.4 * mottling + 0.55 * drag

    def patch(angle, centre, span, depth, slope):
        # A tilted swipe in degrees and model profile mm, including across U=0.
        delta = (360 * u - angle + 180) % 360 - 180
        along = (profile - centre - slope * delta) / depth
        return np.exp(-0.5 * ((delta / span) ** 2 + along ** 2))

    # Broad broken deposits and narrower brushed streaks on the sidewalls.
    dust = np.zeros_like(profile)
    rub = np.zeros_like(profile)
    for wall, count in ((0, 11), (PROFILE, 7)):
        direction = 1 if wall == 0 else -1
        for _ in range(count):
            angle = rng.uniform(0, 360)
            centre = wall + direction * rng.uniform(30, 95)
            slope = rng.uniform(-0.85, 0.85)
            span = rng.uniform(5, 18)
            dust += rng.uniform(0.3, 0.9) * patch(
                angle, centre, span, rng.uniform(6, 17), slope
            )
            rub += patch(angle + rng.normal(0, 3), centre, span * 0.65,
                         rng.uniform(1.6, 4), slope)

    # A diffuse trace under each existing colour spot, strongest at the lip.
    for angle in (31, 210):
        rub += 0.5 * patch(angle + rng.uniform(-2, 2), 15, 5, 6, 0.45)
        dust += 0.38 * patch(angle, 18, 7, 8, -0.25)

    dust *= np.clip(0.72 + 0.36 * mottling + 0.16 * grain, 0, 1.25)
    rub *= np.clip(0.56 + 0.42 * drag + 0.18 * grain, 0, 1)
    # Keep the rolling surface quiet across both modelled grooves.
    shoulder = np.minimum(distance, PROFILE - distance)
    wall_weight = np.clip((123 - shoulder) / 21, 0, 1)
    dust = np.minimum(dust, 1.25) * wall_weight
    rub = np.minimum(rub, 1) * wall_weight
    tone = 4.6 * clouds + 3.2 * mottling + 1.7 * drag + 1.3 * grain + grit
    # A pair of lighter strokes beside the rim is clearest when parked
    # (LA-5017). Yelahanka suggests a wider, warmer patch. Interpret
    # neither the material nor the origin of the discolouration.
    prints = np.zeros_like(profile)
    for i, angle in enumerate((31, 210)):
        # Retain the opposed layout visible on both parked crops, with
        # independent placement and broken margins around each patch.
        angle += ((12.9,14.1) if seed==4801 else (3.8,2.2))[i]
        offset = (360 * u - angle + 180) % 360 - 180
        cross = offset + .42*drag + .36*grain + (.084-.16*i)*(distance-21)
        along = (distance-19.8 + 1.0*mottling + .66*grain + .54*drag)
        shape = ((abs(cross)/rng.uniform(6.85,8.35))**6+(abs(along)/rng.uniform(8.0,10.5))**6)**(1./6.)
        ink = np.clip((1.29-shape)*1.83,0.,1.)
        stain = patch(angle,21,9.8,12,.3)
        wear = np.clip(.55+.22*mottling+.12*drag+.085*grain+.056*grit,.06,.83)
        prints += (.94-.08*i)*(ink*wear+.058*stain)
    # Ground contact lightens the smooth high tracks while the sunken
    # groove floors keep dark rubber. Follow the actual 19-loop profile.
    track = np.clip((shoulder - 88.) / 34., 0., 1.)
    dry = np.clip((abs(shoulder - 133.16) - 2.46) / 3.5, 0., 1.)
    band = track*(dry*(23 + 4.6*drag + 2*grain) - (1.-dry)*35)
    albedo = np.clip(1.8 * tone + 44 * dust + 24 * rub + band, -49, 96)
    roughness = np.clip(8 * clouds - 6 * drag + 14 * dust - 21 * rub + 2 * grain - .43*band,
                        -35, 35)
    height = np.clip(2.5 * grain + 1.5 * grit - 4 * rub, -9, 8)
    fade = np.clip((shoulder - 3) / 9, 0, 1)
    fade = fade * fade * (3 - 2 * fade)
    offsets = np.stack((albedo, roughness, height), axis=-1)
    rgb = np.rint(128 + fade[..., None] * offsets).astype(np.uint8)
    alpha = np.rint(255 * fade * np.clip(prints, 0, 1)).astype(np.uint8)
    return np.dstack((rgb,alpha))


def generate(work):
    """Save the packed plate in the existing work/art directory."""
    output = Path(work) / "art" / "V48-rubber.png"
    right = _tyre(4802)
    left = _tyre(4801)
    Image.fromarray(np.concatenate((right, left), axis=0)).save(output)
    return output


if __name__ == "__main__":
    generate(".research/mk1-exterior")
