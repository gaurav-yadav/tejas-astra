"""Dress the vacant seat. Upper anchors come from the actual V81 web meshes.
The lower drape, twist and cloth contact are visual estimates in model mm.
"""
from math import atan2, cos, sin, sqrt
import numpy as np

from upholstery import _pan_height

# x, y, z and the climb in mm across each 40 mm band. The final approach
# agrees with the two fitting frames. Only the first fitting is near centre.
DRAPE = {
    'L': [
        (2971, 104, 2282, -1.), (2984, 105, 2268, -4.5),
        (3002, 99.5, 2260.0, -1.1), (3019, 91, 2261.3, 2.2),
        (3036, 80, 2269, 9.),
        (3053, 68.4, 2264, 4.2), (3069, 56.4, 2259.8, -.9),
        (3080.8, 42.6, 2262.4, -.6), (3088, 33., 2263.5, 0.),
    ],
    'R': [
        (2984, -84, 2286, -1.3), (3001, -85, 2271, 5.3),
        (3018, -90, 2260.4, 2.), (3033, -94.7, 2261.3, -2.5),
        (3047, -99.8, 2265.8, -5.), (3060, -103.9, 2261., .2),
        (3074, -107.5, 2261.7, .9), (3086, -111., 2264.2, 0.),
    ],
}

# A thin woven strap with slightly raised bound edges. 15 points match
# the inherited cross-section so the upper run and adjusters stay seated.
EDGE = [
    (-19,-2), (19,-2), (19.9,-1.3), (20.,.6), (19.3,1.86),
    (17.6,2.12), (16.62,1.71), (15.,1.94), (0.,2.4),
    (-15.,1.94), (-16.62,1.71), (-17.6,2.12),
    (-19.3,1.86), (-20.,.6), (-19.9,-1.3)
]


def curve(upper, tag):
    ends = upper[-2:]
    guide = [list(q.mean(axis=0)) + [q[1,2]-q[0,2]] for q in ends]
    controls = np.array(guide + DRAPE[tag],dtype=float)
    controls = np.vstack((controls,controls[-1]*2-controls[-2]))
    result = []
    for i in range(1,len(controls)-2):
        a,b,c,d = controls[i-1:i+3]
        count = max(4,round(np.linalg.norm(b[:3]-c[:3])/3.45))
        for j in range(1,count+1):
            t = j/count
            result.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return np.asarray(result)


def lower(upper,tag):
    sign = 1 if tag=='L' else -1
    ctr = curve(upper, tag)
    line = np.vstack((upper[-1].mean(axis=0), ctr[:,:3], 2*ctr[-1,:3]-ctr[-2,:3]))
    for i,(x,y,z,dz) in enumerate(ctr):
        forward = line[i+2]-line[i]
        forward /= np.linalg.norm(forward)
        angle = atan2(forward[1],forward[0])
        transverse = np.array((-sin(angle),cos(angle),0.))
        vertical = np.cross(forward,transverse)
        tilt = atan2(dz,40)
        width = sign*transverse*cos(tilt)+vertical*sin(tilt)
        normal = np.cross(forward,width)*sign
        # Put the band on the padded surface along its underside. Lift both
        # sides together at local creases to avoid reducing the cloth depth.
        ring = []
        for u,h in EDGE:
            foot = line[i+1]+u*width-2*normal
            pos = line[i+1]+u*width+h*normal
            gap = _pan_height(foot[0],foot[1])+.06-foot[2]
            pos[2] += .5*(gap+sqrt(gap*gap+.32))
            ring.append(tuple(pos))
        yield ring


def strip(part, rings, tag):
    shape = part.shape
    n = len(EDGE)
    centres = np.mean(rings,axis=1)
    t = np.r_[0., np.cumsum(np.linalg.norm(np.diff(centres,axis=0),axis=1))]
    t /= t[-1]
    verts = [tuple(v) for ring in rings for v in ring]
    cap = [((u+20)/40,(h+2)/4.4) for u,h in EDGE]
    faces = [list(reversed(range(n)))]
    patches = [('webedge',None)]
    uv = [cap[::-1]]
    flags = [False]
    for j in range(len(rings)-1):
        for i in range(n):
            a = j*n+i
            k = (i+1)%n
            b = j*n+k
            faces.append((a,b,b+n,a+n))
            if i == 0 or 4<=i<12:
                mat = ('webbing','web:'+tag)
                u1,u2 = cap[i][0],cap[k][0]
            else:
                mat = ('webedge',None)
                u1,u2 = 0.,1.
            uv.append([(u1,t[j]),(u2,t[j]),(u2,t[j+1]),(u1,t[j+1])])
            patches.append(mat)
            flags.append(True)
    faces.append(list(range(len(verts)-n,len(verts))))
    uv.append(cap)
    patches.append(('webedge',None))
    flags.append(False)
    shape.append(verts,faces,patches,uv,flags)


def build(kit):
    for tag, count in [('L',61),('R',56)]:
        name = 'SM_TJ_In_ShoulderWeb_'+tag
        raw = np.asarray(kit.seed[name],dtype=float).reshape(count,15,3)
        keep = raw[:37]
        bands = list(keep) + list(lower(keep,tag))
        strip(kit.part(name),bands,tag)
