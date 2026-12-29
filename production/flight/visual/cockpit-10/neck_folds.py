"""Short folded shoulder covers. Coordinates are visual fits in model mm."""
from math import cos, exp, sin


# Inner surface centre, outward normal in XZ, half width and transverse rise.
# Follow the seven V82 bends so the cloth still passes under the upper rim.
_SECTIONS = (
    (2717, 162.14, 2601.25, -.486, .874, 22.5, 1.50),
    (2763.65, 153.07, 2627.1, -.33, .944, 22.5, 1.50),
    (2811.05, 141.07, 2634.0, -.025, 1, 22.5, 1.50),
    (2840.47, 130.04, 2629.08, .265, .965, 22, .72),
    (2860.88, 122.07, 2620.35, .568, .823, 22, 1.22),
    (2880.28, 115, 2601.98, .862, .507, 22, 0),
    (2885.05, 113, 2579.58, .977, .213, 22, 0),
)

# Distance from centre, exposed height and underside return. A pinched
# channel inside each rounded selvage separates the lip from the face.
_HALF = (
    (0, 5.85, 0), (6, 5.68, 0), (12, 5.16, 0), (16, 4.72, 0),
    (17.6, 4.37, .04), (18.3, 4.12, .07), (19.1, 4.48, .11),
    (20.4, 4.39, .22), (21.5, 3.87, .61), (22, 3.02, 1.38),
)
_PROFILE = tuple((-y, h, b) for y, h, b in _HALF[:0:-1]) + _HALF

# Station, top lift, underside lift. Turn the cut ends inward and compress
# the doubled cloth immediately behind each roll.
_END = ((0, -1.75, 1.55), (.016, -.79, .65), (.033, -.08, .07),
        (.055, .27, 0), (.082, .12, 0), (.098, -.33, 0), (.12, -.06, 0))
_ROWS = (_END + tuple((t, 0, 0) for t in
                      (.38, .72, 1, 1.45, 2, 2.55, 3, 3.45, 4, 4.38, 4.7, 5, 5.32, 5.62))
         + tuple((6-t*2, h, b) for t, h, b in reversed(_END)))


def _section(t):
    i = min(int(t), 5)
    return tuple(a + (b-a)*(t-i) for a, b in zip(_SECTIONS[i], _SECTIONS[i+1]))


def _cover(part, tag, side):
    verts, faces, patches, loops, smooth = [], [], [], [], []
    cols = len(_PROFILE)
    last = len(_ROWS)-1
    phase = .37*side
    for t, lift, tuck in _ROWS:
        x, y, z, nx, nz, width, tilt = _section(t)
        end = max(0, 1-min(t, 6-t))
        for across, height, back in _PROFILE:
            u = across/22
            # A little bias in the hem and two unequal soft gathers. Keep
            # their displacement off the strap-facing surface.
            bias = (1 if t < 3 else -1)*end*(1.7*u**4 + .62*sin(5*u+phase))
            if t>5:
                bias += end*(1.97*u*side+1.38*u*u-.87*cos(3.45*u+phase))
            ripple = sin(8*u + 2*t + phase) + .45*cos(14*u - 3*t)
            gather = (.12 + .62*exp(-((t-5.66)/.29)**2)
                      + .36*exp(-((t-.29)/.22)**2))
            fraction = (height-back)/5.85
            crown = height + fraction*lift + gather*ripple*(1-.8*u*u)
            hem = exp(-((t-6.)/.22)**2)
            crown -= hem*(.91*fraction+.2)
            for depth in (crown, back+fraction*tuck*(1-.58*hem)):
                d = depth + .5*tilt*u
                verts.append(part.frame(x + nx*d + nz*bias,
                                        side*(y + width*u + .32*sin(4*t+phase)),
                                        z + nz*d - nx*bias))

    def quad(indices, material, uv, soft=True):
        faces.append(indices)
        patches.append(material)
        loops.append(uv)
        smooth.append(soft)

    square = [(0, 0), (1, 0), (1, 1), (0, 1)]
    stride = 2*cols
    for row in range(last):
        v, v_next = (s[0]/6 for s in _ROWS[row:row+2])
        for col in range(cols-1):
            a = row*stride + 2*col
            top = (a, a+2, a+stride+2, a+stride)
            u, u_next = ((p[0]+22)/44 for p in _PROFILE[col:col+2])
            edge = min(col, cols-2-col)
            if edge >= 3:
                quad(top, ('webbing', 'neck:'+tag),
                     [(u, v), (u_next, v), (u_next, v_next), (u, v_next)])
            else:
                quad(top, ('thread' if edge == 2 else 'webedge', None), square)
            quad(tuple(i+1 for i in reversed(top)), ('webbing', None), square)
        for a, step in ((row*stride, 1), ((row+1)*stride-2, -1)):
            wall = (a, a+stride, a+stride+1, a+1)
            quad(wall[::step], ('webedge', None), square)

    for row, step in ((0, 1), (last, -1)):
        for col in range(cols-1):
            a = row*stride + 2*col
            quad((a, a+1, a+3, a+2)[::step], ('webedge', None), square)
    part.shape.append(verts, faces, patches, loops, smooth)


def build(kit):
    for tag, side in (('L', 1), ('R', -1)):
        _cover(kit.part('SM_TJ_In_NeckFold_'+tag), tag, side)
