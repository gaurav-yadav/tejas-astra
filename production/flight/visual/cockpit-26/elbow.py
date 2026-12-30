"""Right bow fitting study. C26 uses artist coordinates, in millimetres.

Three crops of a single LIMA recording suggest a rounded plate, a dark
curved projection and a shelf with two bright heads. The overlap, curvature
and sizes are estimates. Do not extend the indistinct object below the shelf.
"""
from math import cos,sin,tau


def local(down,across,relief):
    # Tangent to the seated face of the right liner, between existing fixings.
    return (3475.95+.23*across-.008*down-relief,
            -369.0-.28*down-.96*across,2501.15-.96*down+.28*across)


def _stem(p):
    # Elliptical rings change direction from a broad base to an almost
    # upright section at the shoulder. Direction is given by the normal
    # to each ring in the down / relief plane.
    sections=(
        # down, outward, relief, axial slope, two radii
        (10.50, -.85, 4.2,    0.,  6.45, 6.15),
        (10.50, -.85, 6.2,    .02, 6.13, 5.91),
        (10.78, -.77, 8.7,    .21, 5.41, 5.48),
        (11.69, -.59, 11.38,  .45, 5.02, 5.18),
        (13.85, -.31, 14.20,  .82, 4.87, 5.10),
        (16.79, -.13, 16.28, 1.08, 4.98, 5.07),
        (20.12,  .22, 17.56, 1.31, 5.11, 5.20),
        (23.95,  .61, 18.29, 1.48, 5.15, 5.44),
        (30.81,  .74, 18.44, 1.56, 5.16, 5.49),
        (35.19,  .81, 18.43, 1.59, 5.73, 6.04),
        (37.62,  .79, 18.40, 1.60, 6.45, 6.83))
    angles=[tau*i/20 for i in range(20)]
    rings=[[(s+u*cos(a)*cos(turn),v+w*sin(a),z-u*cos(a)*sin(turn)) for a in angles]
           for s,v,z,turn,u,w in sections]
    p.rows(rings,'graphite',smooth=True)


def _shelf(p):
    # Short tapered corners face the pilot. The two ends are wider than
    # the angled elbow above. Small glints travel over the chamfer.
    # The LIMA views show the inner end interrupting the silhouette.
    # Slightly lift it in the transverse plane without moving the stem.
    side=p.space(lambda v,z,s:(s+.182*(v-5.5),v,z))
    def ring(s,t):
        return [(v,z,s) for v,z in (
            (-16.1+t,2.12+t),(14.7-t,2.12+t),(18.07-t,5.96+t),
            (18.07-t,13.24-t),(16.1-t,16.04-t),(6.58-t,26.21-t),
            (-3.89+t,27.18-t),(-9.48+t,25.56-t),(-24.79+t,15.37-t),
            (-26.61+t,12.98-t),(-26.61+t,7.32+t))]
    side.rows([ring(36.5,.85),ring(37.35,0.),ring(41.8,0.),ring(42.8,.92)],
              'graphite',smooth=False)
    # A lower lip is visible. Nothing hanging farther below is inferred.
    side.rows([ring(42.05,1.62),ring(44.7,1.62),ring(45.7,2.40)],
              'metal',smooth=False)
    heads=side.space(lambda v,z,t:(v,z,36.5-t))
    for v,d in ((-20.88,10.67),(13.28,10.01)):
        heads.turn(v,d,[(-1.10,2.68),(.32,2.73),(1.28,2.19),(1.80,1.12)],
                   'metal',n=12)
        heads.shape.patches[-1]=('ash',None)


def apply(p):
    # Thin nearly black shadow line against the liner and a lighter plate.
    p.box(19.03,-.25,-.15,40.7,23.76,4.6,'graphite',r=3.85,b=.74,n=3)
    p.box(18.63,-.27,2.62,37.65,21.22,3.55,'ash',r=3.05,b=.77,n=3)
    p.turn(10.55,-.82,[(3.32,7.89),(5.12,7.74),(6.07,6.83)],'metal',n=18)
    for s,v in ((2.98,-7.83),(3.05,7.38),(30.38,-7.48),(32.56,6.97)):
        p.turn(s,v,[(3.26,1.71),(4.87,1.83),(5.85,1.05)],'metal',n=10)
    _stem(p)
    _shelf(p)
