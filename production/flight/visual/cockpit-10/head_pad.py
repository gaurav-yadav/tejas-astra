"""C10 cloth head pad. Root-space artwork in mm, with provisional cloth gathers."""
from math import cos, exp, hypot, sin, sqrt, tau

HEIGHT = 168.4237
NX, NY = 40, 30
REAR = 60.65


def position(depth, y, h):
    return (2813.798 - 47.952 * h / HEIGHT - depth, y, 2592.0002 + h)


def bell(t):
    return exp(-t*t)


def cloth(y, h):
    # Leave a shallow worn hollow between the slightly fuller shoulders.
    depth = 4.15 + 3.4*(y/104)**2 + 2.6*((h-85)/72)**2
    depth += 2.95 * bell((y+5)/54) * bell((h-89)/47)
    depth -= 4.85 * bell((h-16)/18) * bell(y/92)
    # A few biased gathers that die away towards the middle of the panel.
    side = 102 - .055*h - abs(y)
    for level, lean, strength in ((37, .31, .85), (66, -.18, .48), (127, -.44, .94)):
        line = h - level - lean*side - (9 if y < 0 else 0)
        depth += strength * bell((side-3)/17) * (bell(line/4.7) - .55*bell((line-7)/6))
    top = 152 - h
    for start, lean, strength in ((-71, .45, .92), (-43, -.12, .46), (57, -.27, .76)):
        line = y - start - lean*top
        depth += strength * bell((top-2)/15) * (bell(line/5) - .47*bell((line+7)/6))
    return depth


def panel(u, v, spread=0):
    # Round just the corners, preserving the grain through the resting area.
    h = 84 + (2*v-1)*(68+spread)
    width = 102.5 - .056*h + spread
    y = (2*u-1)*width
    radius = 17 + spread
    a = max(0, 1 - (width-abs(y))/radius)
    b = max(0, 1 - (68+spread-abs(h-84))/radius)
    y -= (1 if u > .5 else -1)*radius*a*(1-sqrt(1-.5*b*b))
    h -= (1 if v > .5 else -1)*radius*b*(1-sqrt(1-.5*a*a))
    return y, h


def perimeter():
    for i in range(NX):
        yield i, 0
    for j in range(NY):
        yield NX, j
    for i in range(NX, 0, -1):
        yield i, NY
    for j in range(NY, 0, -1):
        yield 0, j


def cushion(part):
    verts, faces, patches, uvs, smooth = [], [], [], [], []

    def face(indices, loop, tile=None):
        faces.append(indices)
        patches.append(('olive', tile))
        uvs.append(loop)
        smooth.append(True)

    grain = []
    for j in range(NY+1):
        for i in range(NX+1):
            uv = i/NX, j/NY
            grain.append(uv)
            y, h = panel(*uv)
            verts.append(position(cloth(y, h), y, h))
            if i and j:
                k = len(verts)-1
                quad = (k-NX-2, k-NX-1, k, k-1)
                face(quad, [grain[n] for n in quad], 'head')

    boundary = [j*(NX+1)+i for i, j in perimeter()]
    rim = boundary
    count = len(rim)
    # Pinch along the cord, roll out to the side hem, then tuck under the backing.
    # Each row sets edge spread, depth and residual face contour.
    profile = (
        (2, .75, 1), (4, .48, 1), (7, 1, .94), (10, 2.6, .87),
        (13, 5.8, .78), (15, 11, .62), (16, 18, .45),
        (16, 29, .25), (15.5, 41, .08), (14, 52, 0),
        (11, 58, 0), (6, REAR, 0),
    )
    last_v = 0
    for level, (spread, setback, weight) in enumerate(profile, 1):
        row = []
        for index in boundary:
            u, v = grain[index]
            y, h = panel(u, v, spread)
            y += (2*u-1)*v*4.3*bell((setback-38)/14)
            depth = setback + weight * cloth(*panel(u, v))
            row.append(len(verts))
            verts.append(position(depth, y, h))
        next_v = level / len(profile)
        for i in range(count):
            j = (i+1) % count
            face((rim[i], row[i], row[j], rim[j]),
                 [(last_v,i/count), (next_v,i/count), (next_v,(i+1)/count), (last_v,(i+1)/count)])
        rim = row
        last_v = next_v

    center = len(verts)
    verts.append(position(REAR, 0, 84))
    rear_uv = [(.5 - verts[k][1]/240, (verts[k][2]-2592)/169) for k in rim]
    for i in range(count):
        j = (i+1) % count
        face((center, rim[j], rim[i]), [(.5,.5), rear_uv[j], rear_uv[i]])
    part.shape.append(verts, faces, patches, uvs, smooth)


def piping(part):
    path = [panel(i/NX, j/NY) for i, j in perimeter()]
    count = len(path)
    sides = 8
    verts, faces, uvs = [], [], []
    for i, (y,h) in enumerate(path):
        prev, after = path[i-1], path[(i+1)%count]
        dy, dh = after[0]-prev[0], after[1]-prev[1]
        length = hypot(dy, dh)
        # Seat the cord into the same sampled edge as the cloth.
        for j in range(sides):
            angle = tau*j/sides
            across = 1.48*cos(angle)/length
            depth = cloth(y,h) + .14 - 1.55*sin(angle)
            verts.append(position(depth, y+dh*across, h-dy*across))
            a, b = i*sides, ((i+1)%count)*sides
            k = (j+1)%sides
            faces.append((a+j, b+j, b+k, a+k))
            u, v = i/count, j/sides
            s, t = (i+1)/count, (j+1)/sides
            uvs.append([(u,v), (s,v), (s,t), (u,t)])
    part.shape.append(verts, faces, [('piping', None)]*len(faces), uvs, [True]*len(faces))


def build(kit):
    cushion(kit.part('SM_TJ_HeadPad'))
    piping(kit.part('SM_TJ_In_HeadBorder'))
