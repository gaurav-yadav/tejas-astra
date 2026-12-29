"""C09 vacant-seat cloth study. Root mm, inherited V81 contact planes.

The boxed edges and fold positions are provisional visual choices. Each padded
shell unwraps from the underside, across the crown and back down. V runs
forward (+X), U toward +Y on the pan and outboard on either cheek.
"""
from math import cos, exp, pi, sin, tau


def _bell(t):
    return exp(-t*t)


def _ease(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


def _stations(start, stop, radius, steps):
    """Roll the end faces into the cloth, leaving a small planar end panel."""
    for i in range(5, 0, -1):
        a = i*pi/10
        yield start+radius*(1-sin(a)), 1-cos(a)
    for i in range(steps+1):
        yield start+radius+(stop-start-2*radius)*i/steps, 0.
    for i in range(1, 6):
        a = i*pi/10
        yield stop-radius*(1-sin(a)), 1-cos(a)


def _section(x, left, right, base, crown, roll, divisions, bulge):
    """Traverse the padded section from the middle of the underside."""
    middle = (left+right)/2
    ring = [(x, middle, base)]
    base += .45
    for sign, edge in ((-1, left), (1, right)):
        tangent = edge-sign*roll
        height = crown(tangent)
        side = [(x, tangent, base)]
        for i in range(1, 5):
            a = i*pi/8
            side.append((x, tangent+sign*roll*sin(a), base+roll*(1-cos(a))))
        for i in range(1, 9):
            t = i/9
            y = edge+sign*bulge(t)
            side.append((x, y, base+roll+t*(height-base-2*roll)))
        for i in range(5):
            a = i*pi/8
            side.append((x, tangent+sign*roll*cos(a), height-roll*(1-sin(a))))
        if sign < 0:
            ring.extend(side)
            span = right-left-2*roll
            for j in range(1, divisions):
                y = tangent+span*j/divisions
                ring.append((x, y, crown(y)))
        else:
            ring.extend(reversed(side))
    return ring


def _pan_height(x, y):
    # Leave a level landing beneath the lap tabs and loop. Let the centre
    # sink behind them, with a little fullness against the sewn margins.
    side = abs(y)
    dish = 8.4*_bell((x-2977)/61)*_bell((y+6)/63)
    rim = 1.82*_bell((side-122)/19)*_bell((x-3010)/118)
    nose = 2.3*_bell((x-3200)/18)
    tuck = 1.1*_bell((side-144)/7)*_bell((x-3044)/123)
    folds = 0.
    for sign, root, slope in ((1, 2976, .47), (-1, 2991, .31),
                              (1, 3097, -.52), (-1, 3120, -.42)):
        t = (x-root-slope*(146-sign*y))/9
        folds += _bell((sign*y-135)/36)*(.75*_bell(t-1.6)-1.4*_bell(t))
    # Lateral compression under the seams and the paired shallow stitch runs.
    press = 1.85*_bell((x-2996)/10)*_bell(y/115)
    press += 1.53*_bell((x-3127)/11)*_bell(y/97)
    press += 1.0*_bell((side-65)/7)*_bell((x-3020)/89)
    # Keep the inherited metal and web landing near the front of the pad.
    taper = 1-_ease((x-3034)/34)
    return 2257.5-dish+rim+nose-tuck+folds-press*taper


def _pan(part):
    rings = []
    for x, end in _stations(2759, 3221, 24, 46):
        width = 224-22*end-11*_ease((x-3120)/80)

        def crown(y):
            return 2257.5-24*end+(1-end)*(_pan_height(x, y)-2257.5)

        rings.append(_section(x, -width, width, 2136.5+20*end, crown,
                              16-9*end, 52, lambda t: sin(pi*t)))
    part.rows(rings, 'olive', side_tile='pan')


def _cord(part, path, width, depth, mat):
    # Elliptic welts sit partly inside the cloth. The final coordinate
    # frame also handles the transverse run across the nose.
    rings = []
    for x, y, z in path:
        rings.append([(x, y+width*cos(tau*i/8), z+depth*sin(tau*i/8))
                      for i in range(8)])
    part.rows(rings, mat)


def _seams(part):
    for sign in (-1, 1):
        for offset, width, depth, mat in ((143, 1.45, .93, 'seam'),
                                          (154, .78, .62, 'thread')):
            path = []
            for i in range(41):
                x = 2932+244*i/40
                y = sign*(offset+.54*sin((x-2940)/24+sign)+.19*sin(x/9))
                path.append((x, y, _pan_height(x, y)-.16))
            _cord(part, path, width, depth, mat)

    cross = part.space(lambda y, x, z: (x, y, z))
    for offset, width, depth, mat in ((3172, 1.66, 1.24, 'binding'),
                                      (3178, .83, .66, 'thread')):
        path = []
        for i in range(49):
            y = -162+324*i/48
            x = offset-.95*_bell(y/65)+.28*sin(y/18)
            path.append((y, x, _pan_height(x, y)-.12))
        _cord(cross, path, width, depth, mat)


def _bolster(part, sign, label):
    rings = []
    welt = []
    stitch = []
    for x, end in _stations(2753.5, 3146.5, 23, 48):
        # Gather the inner wall above the existing belt exit. The forward
        # roll narrows on the grip side over the last few stations.
        exit_x = 2986 if sign > 0 else 2978
        gather = _bell((x-exit_x)/27)
        clearance = _ease((x-3082)/42) if sign > 0 else 0.
        inner = 166+9*end+(29 if sign > 0 else 20)*gather
        outer = 229-9*end-26*clearance
        roll = min(15-8*end, (outer-inner)*.34)
        centre = (inner+outer)/2
        top = (2394-3.2*_bell((x-2910)/71)-5*gather
               -8*_ease((x-3060)/70)-9*clearance-22*end)
        fold = centre+3+.85*sin((x-2850)/42+sign)

        def crown(y):
            t = (y-centre)/((outer-inner)/2-roll)
            pinch = 1.45*_bell((y-fold)/2.7)
            ripple = 0.
            for root, slope in ((exit_x-34, .62), (exit_x+24, -.54),
                                (3078+sign*8, .83)):
                d = (x-root-slope*(y-centre))/8
                ripple += (.72*_bell(d+1.7)-1.25*_bell(d))*(1-t)*.5
            return top+(1-end)*(1.3*t-3.2*t*t-pinch+ripple)

        def wall(t):
            crease = _bell((x-exit_x-11-32*t)/10)
            return sin(pi*t)*(1.0-2.1*crease+.46*sin(7*t+x/23))

        rings.append(_section(x, inner, outer, 2199+19*end, crown,
                              roll, 14, wall))
        if end < .5 and x >= 2897:
            welt.append((x, fold, crown(fold)+.25-2*end))
            stitch.append((x, fold-4, crown(fold-4)-.23-2*end))

    part.rows(rings, 'bolster', side_tile='bolster:'+label)
    _cord(part, welt, 1.62, 1.34, 'piping')
    _cord(part, stitch, .72, .58, 'thread')


def build(kit):
    _pan(kit.part('SM_TJ_Cushion'))
    _seams(kit.part('SM_TJ_In_CushionSeam'))
    for sign, label in ((1, 'L'), (-1, 'R')):
        part = kit.part('SM_TJ_Bolster_'+label, lambda x, y, z: (x, sign*y, z))
        _bolster(part, sign, label)
