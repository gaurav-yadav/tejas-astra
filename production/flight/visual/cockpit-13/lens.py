"""Sloping right insert, in C08 deck millimetres.

The close-set rows and coloured returns are provisional visual choices.
"""
from forms import Part, Shape


class _Plate:
    """Replace the flat top of the C08 plate with one connected relief."""

    def __init__(self):
        self.mesh = Shape('C13 inset')
        Part(self.mesh, lambda x, y, z: (x, y, z)).box(
            0, 0, 1.18, 57, 52, 1.8, 'panel', 3.6, .55, 3)
        m = self.mesh
        edge = m.faces.pop()
        m.patches.pop()
        m.uvs.pop()
        m.smooth.pop()
        # Start at the lower left quarter of the original rounded perimeter.
        field = self.grid(edge[8:] + edge[:8], (-26, 8, 26), (-19, 15), 2.08, 'panel')
        self.bank(field[0], -9, 15.7, 2)
        self.bank(field[1], 17, 7.7, 1)

    def install(self, face):
        m = self.mesh
        face.shape.append([face.frame(*p) for p in m.vertices], m.faces,
                          m.patches, m.uvs, m.smooth)

    def point(self, x, y, depth):
        self.mesh.vertices.append((x, y, depth))
        return len(self.mesh.vertices) - 1

    def surface(self, indices, finish, pane=None):
        m = self.mesh
        seal = finish == 'seal'
        custom = pane is not None or finish == 'panel'
        uv = []
        for i in indices:
            x, y, _ = m.vertices[i]
            u = 3/7 + x/1000 if seal else .5 + x/56
            uv.append((u, .5 + y/51))
        m.faces.append(tuple(indices))
        m.uvs.append(uv)
        patch = ('black', 'groove') if seal else (finish, None)
        m.patches.append(('panel','filters') if custom else patch)
        m.smooth.append(False)

    def grid(self, edge, xs, ys, z, finish):
        """Join four corner arcs to a regular field with shared cell edges."""
        rows = [[self.point(x, y, z) for x in xs] for y in ys]
        sides = (rows[0], [r[-1] for r in rows], rows[-1][::-1],
                 [r[0] for r in reversed(rows)])
        n = len(edge) // 4
        for i, side in enumerate(sides):
            arc = edge[i*n:(i+1)*n]
            for a, b in zip(arc, arc[1:]):
                self.surface((a, b, side[0]), finish)
            left, right = arc[-1], edge[((i+1)*n) % len(edge)]
            mid = len(side) // 2
            self.surface((left, right, side[mid]), finish)
            for j, (a, b) in enumerate(zip(side, side[1:])):
                self.surface((left if j < mid else right, b, a), finish)
        return [(a, b, d, c) for low, high in zip(rows, rows[1:])
                for a, b, c, d in zip(low, low[1:], high, high[1:])]

    def opening(self, cell, x, y, w, h, clip, z, finish):
        corners = ((-w+clip, -h), (w-clip, -h), (w, -h+clip), (w, h-clip),
                   (w-clip, h), (-w+clip, h), (-w, h-clip), (-w, -h+clip))
        ring = [self.point(x+a, y+b, z) for a, b in corners]
        if len(cell) == 4:
            for i, a in enumerate(cell):
                self.surface((a, cell[(i+1) % 4], ring[2*i+1], ring[2*i]), finish)
                self.surface((a, ring[2*i], ring[2*i-1]), finish)
        else:
            for i, a in enumerate(cell):
                j = (i+1) % 8
                mat = finish if isinstance(finish, str) else finish[i]
                self.surface((a, cell[j], ring[j], ring[i]), mat)
        return ring

    def bank(self, cell, x, width, columns):
        # Fold a narrow lip back into a shared dark surround.
        base = self.opening(cell, x, -2, width, 15.5, 1.03, 2.08, 'panel')
        lip = self.opening(base, x, -2, width-.16, 15.34, .91, 2.21, 'rubber')
        rim = self.opening(lip, x, -2, width-.30, 15.20, .80, 2.21, 'cap')
        bed = self.opening(rim, x, -2, width-.53, 14.97, .60, 1.96, 'black')
        xs = [x-width+.9, x+width-.9]
        if columns == 2:
            xs.insert(1, x)
        ys = [-16.25 + 5.7*j for j in range(6)]
        slots = self.grid(bed[-1:] + bed[:-1], xs, ys, 1.96, 'seal')
        for i, slot in enumerate(slots):
            row, col = divmod(i, columns)
            u = (xs[col] + xs[col+1]) / 2
            v = (ys[row] + ys[row+1]) / 2
            self.window(slot, u, v)

    def window(self, cell, x, y):
        edge = self.opening(cell, x, y, 6.18, 2.40, .43, 1.96, 'seal')
        line = self.opening(edge, x, y, 6.02, 2.24, .34, 1.87, 'panel')
        seat = self.opening(line, x, y, 5.88, 2.10, .28, 1.49, 'seal')
        # The smoked centre stays below the lip. The changing facet angles
        # catch light on opposite edges without a second coplanar surface.
        bevel = ('rubber', 'black', 'black', 'black', 'cap', 'cap', 'black', 'black')
        glass = self.opening(seat, x, y-.055, 5.65, 1.87, .21, 1.62, bevel)
        centre = self.opening(glass, x, y-.11, 5.27, 1.49, .18, 1.68, 'black')
        self.surface(centre, 'black', pane=(x, y))


def front(deck):
    """Clip the two outboard corners and seat the plate parallel to the sloping rim."""
    outline = [(-31, -28), (31, -28), (33, -26), (33, 22),
               (27, 28), (-27, 28), (-33, 22), (-33, -26)]
    skirt = [(u, 3338 + v, -4.6) for u, v in outline]
    shoulder = [(u, 3338 + v, 12 + .44*v) for u, v in outline]
    rim = [(.96*u, 3338 + .95*v, 13.2 + .44*.95*v) for u, v in outline]
    deck.rows([skirt, shoulder, rim], 'frame', smooth=False)

    c = (1 + .44**2)**-.5
    s = .44*c
    face = deck.space(lambda u, v, d: (u, 3338 + c*v - s*d, 13.2 + s*v + c*d))
    face.box(0, 0, .12, 59, 54, 1, 'black', 4, .22, 2)
    _Plate().install(face)
    for u in (-24.5, 24.5):
        for v in (-22, 22):
            face.disc(u, v, 2.21, 1.75, .62, 'steel', 12, .15, tile='slot')
