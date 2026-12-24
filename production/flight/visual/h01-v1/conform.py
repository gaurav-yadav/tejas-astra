"""Seat the two existing H01-V1 service prints on the frame-one skin."""

from contextlib import ExitStack


# Keep marks.py's lateral paint lift. Test a tighter envelope around the
# artwork than the actual skin, so even a shallow crease triggers refinement.
LIFT = 0.00048
TOLERANCE = 0.00024


def _skin(body, graph):
    from mathutils.bvhtree import BVHTree

    evaluated = body.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    try:
        mesh.calc_loop_triangles()
        return BVHTree.FromPolygons(
            [v.co.copy() for v in mesh.vertices],
            [tuple(t.vertices) for t in mesh.loop_triangles],
            all_triangles=True,
        )
    finally:
        evaluated.to_mesh_clear()


def _project(skin, vertex, side):
    x, _, z = vertex.co
    hit, normal, _, _ = skin.ray_cast((x, side * 2.0, z), (0, -side, 0), 2.0)
    if hit is None or normal.y * side < 0.12:
        raise ValueError(f"Missing outward body patch at {side=}, {x=}, {z=}")
    vertex.co.y = hit.y + side * LIFT


def _crossings(skin, points, triangles, shift):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    delta = Vector((0, shift, 0))
    sheet = BVHTree.FromPolygons([p + delta for p in points], triangles, all_triangles=True)
    return {i for i, _ in sheet.overlap(skin)}


def _bisect(edge, skin, side):
    import bmesh

    # Split both incident triangles at the same vertex, retaining face order,
    # material slots and interpolated loop data even across UV seams.
    ends = tuple(edge.verts)
    neighbours = [(face, next(v for v in face.verts if v not in ends))
                  for face in edge.link_faces]
    _, middle = bmesh.utils.edge_split(edge, ends[0], 0.5)
    _project(skin, middle, side)
    for face, opposite in neighbours:
        bmesh.utils.face_split(face, middle, opposite)


def _fit(bm, skin, side):
    import bmesh

    before = len(bm.verts)
    bmesh.ops.triangulate(bm, faces=list(bm.faces), quad_method="FIXED")
    for vertex in bm.verts:
        _project(skin, vertex, side)

    def span(edge):
        delta = edge.verts[0].co - edge.verts[1].co
        return delta.x**2 + delta.z**2

    for iteration in range(21):
        bm.verts.index_update()
        points = [v.co for v in bm.verts]
        faces = list(bm.faces)
        triangles = [tuple(v.index for v in face.verts) for face in faces]
        bad = _crossings(skin, points, triangles, -side * TOLERANCE)
        bad.update(_crossings(skin, points, triangles, side * TOLERANCE))
        if not bad:
            break
        if iteration == 20 or len(points) > 8 * before:
            raise ValueError(f"Unresolved service print on {side=}: {len(bad)} faces")
        # A long narrow stroke can cross a ridge between two seated corners.
        # Bisect its longest projected edge first, once per shared edge.
        edges = dict.fromkeys(max(faces[i].edges, key=span) for i in sorted(bad))
        for edge in edges:
            _bisect(edge, skin, side)

    if _crossings(skin, points, triangles, 0):
        raise ValueError(f"Service print still intersects body on {side=}")
    bm.normal_update()
    if any(len(f.verts) != 3 or f.calc_area() <= 1e-17 for f in bm.faces):
        raise ValueError("Invalid service triangle")
    if any(not e.is_boundary and not e.is_contiguous for e in bm.edges):
        raise ValueError("Inconsistent service edges")
    gaps = []
    for point in points:
        near, normal, _, gap = skin.find_nearest(point)
        if (point - near).dot(normal) <= 0 or gap > LIFT + 1e-6:
            raise ValueError(f"Unexpected service gap at {point[:]}")
        gaps.append(gap)
    return dict(original_vertices=before, vertices=len(points), triangles=len(faces),
                rounds=iteration, signed_min=min(gaps), signed_max=max(gaps),
                intersecting_pairs=0)


def apply():
    import bmesh
    import bpy

    scene = bpy.context.scene
    if scene.frame_current != 1:
        raise ValueError("Service prints require frame 1")
    body = scene.objects["SM_TJ_Body"]
    root = scene.objects["TJ • Root"]
    skin = _skin(body, bpy.context.evaluated_depsgraph_get())
    report = {}
    with ExitStack() as stack:
        pending = []
        for suffix, side in (("L", 1), ("R", -1)):
            obj = scene.objects["SM_TJ_V1_Service_" + suffix]
            mesh = obj.data
            if (body.parent != root or obj.parent != root or obj.matrix_world != body.matrix_world
                    or mesh.users != 1 or mesh.is_editmode or obj.modifiers):
                raise ValueError("Unexpected V1 service setup: " + obj.name)
            bm = bmesh.new()
            stack.callback(bm.free)
            bm.from_mesh(mesh)
            if bm.loops.layers.uv.get("UV_Base") is None:
                raise ValueError("Expected UV_Base on " + obj.name)
            report[obj.name] = _fit(bm, skin, side)
            pending.append((mesh, bm))

        # Stage and validate both sides before touching either original mesh.
        for mesh, bm in pending:
            bm.to_mesh(mesh)
            mesh.update()
    return dict(frame=1, host=body.name, lateral_offset=LIFT, objects=report)
