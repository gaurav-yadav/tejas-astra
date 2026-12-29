"""C14 paired shallow floor pans and taller toe inserts. Artist dimensions in model mm."""
from footwells import _toe, _toe_plane
from pads import _TallerToe


def _pan(tray, x, side):
    # Preserve the tub junction and the narrow channel beside the centre plinth.
    tray.box(3342, 119.75, 2140.25, 304, 124.5, 5.5, 'panel', 6, .8)
    front = x - 32.
    end = 3229.
    length = front - end
    heel = tray.space(lambda u,v,d: ((end + front)*.5 + v, 122 - u, 2143 + d))
    heel.box(0, 0, .03, 90.4, length, .66, 'black', 2.8, .21, 2)
    heel.box(0, 0, .40, 88.2, length - 2.1, .66, 'darkmetal', 2.2, .23, 2,
             tile='heel:' + side)
    for u in (-50.5, 50.5):
        for v in (-.35 * length, .28 * length):
            heel.disc(u, v, .025, 2.6, .40, 'black', 12)
            heel.disc(u, v, .25, 2.1, .48, 'steel', 12, b=.13, tile='slot')
    for at in (70., 176.):
        def profile(y):
            return [(x-55, y, 2142), (x+33, y, 2142), (x+33, y, 2159),
                    (x+27, y, 2161), (x-12, y, 2157), (x-55, y, 2145)]
        tray.rows([profile(at-1.2), profile(at+1.2)], 'frame', smooth=False)


def _bridges(slope):
    # Model the dark face behind each foot and the short glints on either side.
    # A short inner bracket leaves the centre display surround clear.
    raw = slope
    slope = raw.space(lambda u,v,d: (u - .53*max(0.,u-37.),v,d))
    raw.box(-5.75, 7, -32.0, 101.5, 87.5, 7, 'black', r=3, b=.67)
    for direction in (-1,1):
        slope.box(direction * 52.5, 4., -14.4, 8.8, 42, 32.5, 'panel', 2.3, .64, 2)
        # The perimeter and hex head sit on the side cheek, below the display.
        slope.box(direction * 52.5, 4., 1.7, 7.4, 37., 2.3, 'frame', 2., .56, 2)
        slope.disc(direction * 52.5, 17., 3., 2.61, 1.25, 'darkmetal', n=6, b=.28, tile='slot')
        axle = slope.space(lambda a,b,d: (direction*d, 3.+a, b-1.))
        axle.turn(0, 0, [(35.,5.), (38.,5.), (38.,6.9), (39.1,7.35), (41.8,7.35),
                          (42.25,6.91), (42.25,4.24), (50.,4.24)], 'darkmetal', 14)
        axle.disc(0, 0, 45.4, 4.88, 7.15, 'steel', 14, b=.24)
        axle.disc(0, 0, 47.7, 5.53, 1.63, 'frame', 14, b=.26)
        axle.disc(0, 0, 42.45, 5.15, .88, 'black', 14, b=.19)


def build(kit, inset=58., rise=26., offset=123.):
    """Build fixed, mirrored lower details without changing a display or carrier."""
    if not (38 <= inset <= 84 and 8 <= rise <= 33 and 121 <= offset <= 125):
        raise ValueError('Outside the photo study')
    for side,sign in (('L',1),('R',-1)):
        local=_toe_plane(offset)
        def point(u,v,d):
            x,y,z=local(u,v,d)
            return x-inset,sign*y,z
        pad=kit.part('ToePad_'+side,point)
        _toe(_TallerToe(pad,rise),side)
        tray=kit.part('Footwell_'+side)
        _pan(tray.space(lambda x,y,z:(x,sign*y,z)),3444.-inset,side)
        _bridges(tray.space(point))
