"""Small closed lofts for the three C08 stations. Model coordinates in mm.
No Blender dependency. UVs here are local to a swatch, with top-left text
orientation controlled by the caller's authoring frame.
"""
from math import cos, sin, tau, dist, isfinite
from itertools import accumulate

NAMES = ('PowerGrip', 'AftBank_L', 'AftBank_R',
         'SidePanel_L', 'SidePanel_R', 'RailInsert_L', 'RailInsert_R',
         'Footwell_L', 'Footwell_R', 'ToePad_L', 'ToePad_R')
PREFIX = 'SM_TJ_In_'


def norm(values):
    total = sum(values)
    if not total > 1e-7:
        raise ValueError("Collapsed loft")
    return [s/total for s in accumulate(values, initial=0.)]


def planar(loop):
    """End-cap UVs follow the local plane. For a vertical cap use its two widest axes."""
    lo = [min(v) for v in zip(*loop)]
    extent = [max(v)-a for v,a in zip(zip(*loop), lo)]
    axes = (0, 1)
    if min(extent[:2]) < 1e-7:
        axes = sorted(range(3), key=extent.__getitem__, reverse=True)[:2]
    return [tuple((p[k]-lo[k])/extent[k] for k in axes) for p in loop]


def volume6(vertices, faces):
    """Use the shell origin to avoid cancellation with far-from-origin parts."""
    x,y,z = vertices[0]
    xyz = [(a-x,b-y,c-z) for a,b,c in vertices]
    s = 0.
    for face in faces:
        a,b,c = xyz[face[0]]
        for i,j in zip(face[1:], face[2:]):
            d,e,f = xyz[i]
            g,h,k = xyz[j]
            s += a*(e*k-f*h)+b*(f*g-d*k)+c*(d*h-e*g)
    return s


class Shape:
    def __init__(self, name):
        self.name = name
        self.vertices = []
        self.faces = []
        self.patches = []
        self.uvs = []
        self.smooth = []
        self.solids = []

    def append(self, verts, faces, patches, uvs, smooth):
        offset = len(self.vertices)
        if not all(isfinite(n) for v in verts for n in v):
            raise ValueError("Invalid vertex in "+self.name)
        vol = volume6(verts, faces)
        if abs(vol) < 1e-7:
            raise ValueError("Zero volume in "+self.name)
        self.solids.append((offset,len(verts),len(self.faces),len(faces)))
        self.vertices.extend(verts)
        step = 1 if vol > 0 else -1
        self.faces.extend(tuple(offset + i for i in f[::step]) for f in faces)
        self.patches.extend(patches)
        self.uvs.extend([loop[::step] for loop in uvs])
        self.smooth.extend(smooth)

    def triangles(self):
        return sum(len(f)-2 for f in self.faces)


class Part:
    def __init__(self, shape, frame):
        self.shape = shape
        self.frame = frame

    def space(self, frame):
        return Part(self.shape, lambda x,y,z: self.frame(*frame(x,y,z)))

    def rows(self, rings, mat, smooth=True, tile=None, side_tile=None):
        """Build a capped stack. Preserve flat cap normals and continuous side UVs."""
        rings = [list(row) for row in rings]
        count, n = len(rings), len(rings[0])
        if n < 3 or count < 2 or any(len(layer)!=n for layer in rings):
            raise ValueError("Inconsistent rows on "+self.shape.name)
        verts = [tuple(self.frame(*v)) for ring in rings for v in ring]
        faces = [list(reversed(range(n)))]
        patches = [(mat,None)]
        uvs = [planar(rings[0])[::-1]]
        flags = [False]
        # A single seam down the back. Separate UV shells for both caps.
        u = norm([sum(dist(r[i], r[(i+1)%n]) for r in rings) for i in range(n)])
        v = norm([sum(dist(a,b) for a,b in zip(l,h)) for l,h in zip(rings,rings[1:])])
        for level in range(count-1):
            for i in range(n):
                j = level*n+i
                k = level*n+(i+1)%n
                faces.append([j,k,k+n,j+n])
                uvs.append([(u[i],v[level]),(u[i+1],v[level]),
                            (u[i+1],v[level+1]),(u[i],v[level+1])])
                patches.append((mat,side_tile))
                flags.append(smooth)
        faces.append(list(range(len(verts)-n,len(verts))))
        patches.append((mat,tile))
        uvs.append(planar(rings[-1]))
        flags.append(False)
        self.shape.append(verts,faces,patches,uvs,flags)

    def box(self,x,y,z,w,h,d,mat,r=0,b=0,n=3,tile=None):
        if (min(w,h,d)<=0 or not 0<=r<min(w,h)*.5 or not 0<=b<min(w,h,d)*.5
                or (r and b>=r) or n<1):
            raise ValueError(f"Invalid box in {self.shape.name}: {w,h,d,r,b,n}")
        def ring(shrink,level):
            if not r:
                return [(x+a*(w*.5-shrink),y+c*(h*.5-shrink),level)
                        for a,c in ((1,1),(-1,1),(-1,-1),(1,-1))]
            points = []
            for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for u in range(n+1):
                    angle=tau*.25*(j+u/n)
                    points.append((x+sx*(w*.5-r)+(r-shrink)*cos(angle),
                                   y+sy*(h*.5-r)+(r-shrink)*sin(angle),level))
            return points
        a,c = z-d*.5,z+d*.5
        rows = [ring(b,a),ring(0,a+b),ring(0,c-b),ring(b,c)] if b else [ring(0,a),ring(0,c)]
        self.rows(rows,mat,smooth=bool(r and n>1),tile=tile)

    def turn(self,x,y,profile,mat,n=16,tile=None,smooth=True,phase=0,side_tile=None):
        if n<3 or min(r for z,r in profile)<=0:
            raise ValueError("Bad revolved profile in "+self.shape.name)
        unit = [(cos(phase+tau*i/n),sin(phase+tau*i/n)) for i in range(n)]
        self.rows([[(x+a*r,y+b*r,z) for a,b in unit] for z,r in profile],
                  mat,smooth,tile,side_tile)

    def disc(self,x,y,z,r,d,mat,n=16,b=0,tile=None):
        if not 0<=b<min(r,d*.5):
            raise ValueError(f"Bad disc in {self.shape.name}: {r,d,b}")
        a,c=z-.5*d,z+.5*d
        ring=[(a,r-b),(a+b,r),(c-b,r),(c,r-b)] if b else [(a,r),(c,r)]
        self.turn(x,y,ring,mat,n=n,tile=tile,smooth=n>=10)


class Kit:
    def __init__(self):
        self.parts = {}

    def part(self,name,fn=None):
        if name in self.parts or name not in NAMES:
            raise ValueError("Duplicate or out of scope: "+name)
        shape = self.parts[name] = Shape(name)
        return Part(shape,fn or (lambda x,y,z:(x,y,z)))

    def tiles(self):
        return {patch for shape in self.parts.values() for patch in shape.patches}


def controls():
    import throttle, consoles, footwells
    kit = Kit()
    for source in (throttle,consoles,footwells):
        source.build(kit)
    if set(kit.parts)!=set(NAMES) or any(not s.vertices for s in kit.parts.values()):
        raise ValueError("Incomplete C08 station set")
    return kit
