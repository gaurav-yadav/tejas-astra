"""H01-V1 second study, moving plate openings at frame one."""

from math import cos, radians, sin


def _weights(lip):
    # Original plate.py parameter space. The four straight-side endpoints
    # (2, 3, 8, 9) sample one bilinear patch per ring, including its paint.
    inset = .00155 if lip else 0.0
    half_run = .014 + inset
    half_span = .18 + 10 * inset
    radius = .013 + inset
    # Five equal chords per half circle, with one straddling each tip.
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        angles = (18, 54, 90) if sx == sy else (90, 54, 18)
        for degrees in angles:
            angle = radians(degrees)
            x = sx * (.018 + radius * cos(angle))
            t = sy * (.145 + 10 * inset) * sin(angle)
            u = .5 + .5 * x / half_run
            v = .5 + .5 * t / half_span
            yield ((1-u)*(1-v), u*(1-v), u*v, (1-u)*v)


def _reshape(points):
    result = {}
    for start in range(120, 408, 36):
        for base in (start, start + 12, start + 24):
            corners = [points[base + i] for i in (2, 3, 8, 9)]
            for offset, weights in enumerate(_weights(base == start)):
                result[base + offset] = tuple(
                    sum(w * value for w, value in zip(weights, axis))
                    for axis in zip(*corners)
                )
    return result


def _prepare(mesh):
    if mesh.users != 1 or len(mesh.vertices) != 432 or len(mesh.polygons) != 446:
        raise ValueError(f"Unexpected H01-V1 brake mesh: {mesh.name}")
    points = [v.co.copy() for v in mesh.vertices]
    edges = {tuple(sorted(e.vertices)) for e in mesh.edges}
    for base in range(120, 408, 12):
        lip = (base - 120) % 36 == 0
        expected = .0311 if lip else .028
        if abs((points[base+3] - points[base+2]).length - expected) > .0006:
            raise ValueError(f"Unexpected or already revised slot at {mesh.name} {base}")
        for i in range(12):
            edge = tuple(sorted((base + i, base + (i+1) % 12)))
            if edge not in edges:
                raise ValueError(f"Missing slot edge {edge} on {mesh.name}")

    # The fourth opening sits entirely above the UV_Base island break.
    # Check continuity within each rim before using its own paint samples.
    loops = [(loop.index, loop.vertex_index) for loop in mesh.loops
             if 120 <= loop.vertex_index < 408]
    edits = []
    for layer in mesh.uv_layers:
        samples = {}
        for index, vertex in loops:
            uv = layer.data[index].uv.copy()
            if (samples.setdefault(vertex, uv) - uv).length > .00001:
                raise ValueError(f"Split slot UV at {mesh.name} {layer.name} {vertex}")
        edits.append((layer, _reshape(samples)))
    return _reshape(points), loops, edits


def apply():
    import bpy

    scene = bpy.context.scene
    if scene.frame_current != 1:
        raise ValueError("Slot study requires frame 1")
    plates = [scene.objects["SM_TJ_AirBrake_" + side] for side in "LR"]
    pending = [(obj, _prepare(obj.data)) for obj in plates]
    notes = {}
    for obj, (positions, loops, edits) in pending:
        mesh = obj.data
        for vertex, point in positions.items():
            mesh.vertices[vertex].co = point
        for layer, mapping in edits:
            for index, vertex in loops:
                layer.data[index].uv = mapping[vertex]
        mesh.update()
        notes[obj.name] = dict(openings=8, moved_vertices=len(positions),
                               uv_layers=[layer.name for layer, _ in edits])
    return notes
