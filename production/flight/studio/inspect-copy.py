"""Read the saved art on a guarded copy before activating any studio overlays."""
from collections import Counter
import json
from math import isfinite
from pathlib import Path
import re
import runpy

import bpy

# Read the guard directly, even in a checkout with stale Blender bytecode.
guard = runpy.run_path(str(Path(__file__).resolve().parents[1] / "live3d/rig.py"))
V80 = guard["V80"]
guard["check_copy"]()
scene = bpy.context.scene
assert scene.frame_current == 1
assert len(bpy.data.objects) == 775 and len(bpy.data.actions) == 32
view = bpy.context.view_layer
graph = bpy.context.evaluated_depsgraph_get()
objects = list(scene.objects)
visible = [o for o in objects if o.visible_get(view_layer=view)]
drawn = [o for o in visible if o.type in {"MESH", "CURVE", "SURFACE", "FONT", "META"}]
lod = re.compile(r"^LOD(?:_|\b)", re.IGNORECASE)
lod_groups = [c for c in bpy.data.collections if lod.match(c.name)]
counts = Counter()
materials = set()
by_collection = {}
by_type = Counter()
largest = []
rotated = []
for c in bpy.data.collections:
    if c.name.startswith(("/", "~")) or "\\" in c.name or ":/" in c.name:
        raise ValueError("Expected a plain collection label")
for o in drawn:
    obj = o.evaluated_get(graph)
    if not all(isfinite(n) for row in obj.matrix_world for n in row):
        raise ValueError("Non-finite world transform")
    counts["non_unit_local_scale"] += int(any(abs(n-1) > 1e-5 for n in o.scale))
    counts["non_identity_local_rotation"] += int(abs(abs(o.matrix_basis.to_quaternion().w)-1) > 1e-6)
    counts["negative_world_determinant"] += int(obj.matrix_world.to_3x3().determinant() < 0)
    counts["render_disabled"] += int(o.hide_render)
    counts["in_multiple_collections"] += int(len(o.users_collection) > 1)
    counts["animated_objects"] += int(bool(o.animation_data and o.animation_data.action))
    mesh = obj.to_mesh()
    try:
        if mesh is None:
            raise ValueError("Missing evaluated mesh")
        triangles = sum(len(face.vertices)-2 for face in mesh.polygons)
        counts["evaluated_triangles"] += triangles
        group = o.users_collection[0].name if len(o.users_collection) == 1 else "(unassigned or shared)"
        row = by_collection.setdefault(group, Counter())
        row["objects"] += 1
        row["triangles"] += triangles
        row["without_uv"] += int(not mesh.uv_layers)
        by_type[o.type] += triangles
        largest.append((triangles, o.name, group))
        if abs(abs(o.matrix_basis.to_quaternion().w)-1) > 1e-6:
            rotated.append(o.name)
        counts["evaluated_vertices"] += len(mesh.vertices)
        counts["no_uv_layer"] += int(not mesh.uv_layers)
        materials.update(m.name for m in mesh.materials if m)
    finally:
        obj.to_mesh_clear()

images = [i for i in bpy.data.images if i.source in {"FILE","TILED","SEQUENCE","MOVIE"}]
packed = [i for i in images if i.packed_files]
loose = [i for i in images if not i.packed_files]
assert len(packed) == 108, "Expected the V80 packed image inventory"
assert scene.frame_current == 1 and not bpy.data.is_dirty
report = dict(
    source=V80, blender=bpy.app.version_string, frame=scene.frame_current,
    objects_in_file=len(bpy.data.objects), scene_object_types=dict(Counter(o.type for o in objects)),
    visible_types=dict(Counter(o.type for o in visible)),
    render_hidden=sum(bool(o.hide_render) for o in objects),
    visible_surface_objects=len(drawn), visible_surface_totals=dict(counts),
    visible_material_slots_distinct=len(materials),
    triangles_by_type=dict(by_type), by_collection=by_collection,
    top_objects=[dict(triangles=n, name=name, collection=group) for n,name,group in sorted(largest,reverse=True)[:15]],
    rotated=sorted(rotated),
    collections=len(bpy.data.collections), lod_named_collections=len(lod_groups),
    helper_candidates=dict(Counter(o.type for o in objects if o.type in {"EMPTY","CAMERA","LIGHT","ARMATURE"})),
    linked_libraries=len(bpy.data.libraries), packed_images=len(packed), unpacked_file_images=len(loose),
    missing_unpacked_paths=sum(not i.filepath or not Path(bpy.path.abspath(i.filepath)).is_file() for i in loose),
    actions=sorted(a.name for a in bpy.data.actions),
    scope="Saved frame 1, active view layer. Includes visible cockpit and presentation geometry. No instance expansion, export, draw-call count, performance verdict or simulator test."
)
print("TEJAS_INVENTORY "+json.dumps(report,sort_keys=True))
