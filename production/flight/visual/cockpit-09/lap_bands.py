"""Loose lap cloth over the two C09 webs. Provisional stowage in art mm."""
import numpy as np

from upholstery import _pan_height
import webbing


# Cubic plan curves from just inside the gathered cheek to the loose end.
# Each terminates over its own shoulder web, at the back of the keeper.
PATH = {
    'L': [(2974, 205), (3015, 167), (3056, 89), (3090.8, 42.6)],
    'R': [(2966, -194), (3010, -147), (3031, -95), (3076, -108.1)],
}

GUIDE = {'L': 24, 'R': 14}
TRIM = ('seam', 'thread', 'binding', 'thread', 'seam')

# Bottom across to +U, then around the binding and back over the face.
SECTION = [
    (-14, 0), (-10, 0), (-5, 0), (0, 0), (5, 0), (10, 0), (14, 0),
    (15, .78), (15, 2.39), (14.48, 3.23), (13.4, 3.56), (12.4, 3.21),
    (10, 3.4), (5, 3.56), (0, 3.65), (-5, 3.56), (-10, 3.4),
    (-12.4, 3.21), (-13.4, 3.56), (-14.48, 3.23), (-15, 2.39), (-15, .78)
]


def _drape(seed, tag):
    upper = np.asarray(seed).reshape(-1, 15, 3)[:37]
    web = np.array(list(webbing.lower(upper, tag)))[:, 3:14].reshape(-1, 3)
    a, b, c, d = np.array(PATH[tag], dtype=float)
    t = np.linspace(0, 1, 65)[:, None]
    s = 1 - t
    line = s**3*a + 3*s*s*t*b + 3*s*t*t*c + t**3*d
    along = s*s*(b-a) + 2*s*t*(c-b) + t*t*(d-c)
    across = np.column_stack((-along[:, 1], along[:, 0]))
    across /= np.linalg.norm(across, axis=1)[:, None]

    # Support the cloth over the actual shoulder ridge. A rounded falloff
    # bridges the steps at the selvage, leaving a narrow shadow underneath.
    lanes = np.arange(-15, 16, 5)
    points = line[:, None, :] + across[:, None, :]*lanes[None, :, None]
    distance = np.linalg.norm(points[:, :, None, :] - web[:, :2], axis=-1)
    support = (web[:, 2] - np.hypot(6, distance*.87) + 6
               - .7*np.maximum(0, distance-15)).max(axis=2)
    pan = np.array([[_pan_height(x, y) for x, y in row] for row in points])
    roll = 2259 + (22 - .35*lanes)*np.exp(-(t/.21)**2)
    floor = np.maximum.reduce((support + .88, pan + 1.25, roll))
    # Ease the cloth across contact transitions and flatten the cut ends.
    contact = floor.copy()
    for _ in range(4):
        padded = np.pad(floor, 1, mode='edge')
        floor = sum(padded[i:i+len(t), j:j+len(lanes)] for i in range(3)
                    for j in range(3)) / 9
    correction = np.maximum(0, contact-floor).max(axis=1, keepdims=True)
    # Spread a local lift along the length to soften isolated high spots.
    spread = np.abs(t - t.T)
    floor += np.maximum(0, correction.T - 340*spread**2).max(axis=1, keepdims=True)
    # Ease the tip up onto the doubled cloth at the fitting.
    landing = 2266.24 if tag == 'R' else 2267.31
    floor = np.maximum(floor, landing - 35*(1-t)**1.3)
    # One shallow woven guide per side. Raised edges cast a seam shadow.
    guide = GUIDE[tag]
    rings = []
    for i, (centre, axis) in enumerate(zip(line, across)):
        ring = []
        rise = {1: 1.36, 2: 1.18, 3: 1.14, 4: 1.34}.get(i-guide, 0.)
        fold = 1.55*np.exp(-((i-62)/2.1)**2)
        for u, h in SECTION:
            x, y = centre + u*axis
            z = np.interp(u, lanes, floor[i])
            # Tuck the end back into itself and leave a soft crest.
            if i == 64:
                z += .49
                h *= .71
            ring.append((x, y, z+h + (rise+fold)*h/3.65))
        rings.append(ring)
    return rings


def build(kit):
    for tag in 'LR':
        rings = _drape(kit.seed['SM_TJ_In_ShoulderWeb_'+tag], tag)
        shape = kit.part('SM_TJ_In_LapEdge_'+tag).shape
        vertices = [point for ring in rings for point in ring]
        centres = np.mean(rings, axis=1)
        lengths = np.linalg.norm(np.diff(centres, axis=0), axis=1)
        v = np.r_[0., np.cumsum(lengths)]
        v /= v[-1]
        n = len(SECTION)
        edge = ('webedge', None)
        guide = GUIDE[tag]
        fabric = ('webbing', 'lap:'+tag)
        faces, patches, uvs, smooth = [], [], [], []
        for j in range(len(rings)-1):
            for i in range(n):
                k = (i+1) % n
                a, b = j*n+i, j*n+k
                faces.append((a, b, b+n, a+n))
                v0, v1 = v[j:j+2]
                if guide <= j < guide+len(TRIM):
                    patches.append((TRIM[j-guide], None))
                    lo, hi = 0., 1.
                    v0, v1 = 0., 1.
                elif i < 6 or 9 <= i < 19:
                    patches.append(fabric)
                    lo, hi = ((SECTION[p][0]+15)/30 for p in (i, k))
                else:
                    patches.append(edge)
                    lo, hi = 0., 1.
                uvs.append([(lo, v0), (hi, v0), (hi, v1), (lo, v1)])
                smooth.append(True)
        cap = [((u+15)/30, h/4) for u, h in SECTION]
        for start, step in ((0, -1), (len(vertices)-n, 1)):
            # Split the curved end along the weave, avoiding a concave ngon.
            cuts = [(0, 1, 16, 17), (1, 2, 15, 16), (2, 3, 14, 15),
                    (3, 4, 13, 14), (4, 5, 12, 13), (5, 6, 11, 12),
                    (6, 7, 8, 9, 10, 11), (17, 18, 19, 20, 21, 0)]
            for cut in cuts:
                faces.append([start+p for p in cut[::step]])
                patches.append(edge)
                uvs.append([cap[p] for p in cut[::step]])
                smooth.append(False)
        shape.append(vertices, faces, patches, uvs, smooth)
