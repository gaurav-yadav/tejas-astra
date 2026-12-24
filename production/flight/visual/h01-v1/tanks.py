"""H01 optional pair. Adjust reflected highlights on existing painted faces."""

import bpy
from mathutils import Vector


# Provisional relative roughness. Mk1 14:16.36 shows a long soft reflection,
# 01:40 and 03:42 show a much narrower glint over the shell. The existing
# TankBlend already has a separate face strip between two TankJoin returns.
_FINISHES = (
    ("TankShell", 0, "M_TJ_TankGrey", "M_TJ_V1_TankShell", 0.84),
    ("TankBlend", 1, "M_TJ_ReturnGrey", "M_TJ_V1_TankLip", 0.68),
)


def _pair_mesh(stem):
    pair = bpy.data.collections["10  |  Tank pair"].objects
    left, right = (pair[f"SM_TJ_{stem}_{side}"] for side in "LR")
    mesh = left.data
    if mesh != right.data or mesh.users != 2:
        raise ValueError(f"Unexpected mesh sharing for {stem}")
    if stem == "TankBlend":
        # Check both flanks of the shared mesh, even with the pair excluded.
        strip = [p for p in mesh.polygons if p.material_index == 1]
        lateral = Vector((0, 1, 0))
        if len(strip) != 16 or sum(p.center.dot(lateral) > 0 for p in strip) != 8:
            raise ValueError("Expected the H01 strip on both flanks")
    return mesh


def _scale_roughness(material, factor):
    tree = material.node_tree
    shader = tree.nodes["Principled BSDF"]
    roughness = shader.inputs["Roughness"]
    if not roughness.is_linked:
        roughness.default_value *= factor
        return

    # Preserve the shell's existing paint variation and normal path.
    source = roughness.links[0].from_socket
    scale = tree.nodes.new("ShaderNodeMath")
    scale.operation = "MULTIPLY"
    scale.label = "Tank satin roughness"
    scale.location = shader.location + Vector((-190, -310))
    scale.inputs[1].default_value = factor
    tree.links.new(source, scale.inputs[0])
    tree.links.new(scale.outputs[0], roughness)


def apply():
    """Edit shared tank slots directly, independent of view-layer exclusion."""
    if bpy.context.scene.frame_current != 1:
        raise ValueError("Apply the H01 tank finish at frame 1")

    pending = []
    for stem, slot, original, name, factor in _FINISHES:
        mesh = _pair_mesh(stem)
        source = mesh.materials[slot]
        if source.name == name:
            continue
        if source.name != original or name in bpy.data.materials:
            raise ValueError(f"Unexpected tank finish for {stem} slot {slot}")
        pending.append((mesh, slot, source, name, factor))

    copies = []
    try:
        for mesh, slot, source, name, factor in pending:
            material = source.copy()
            source.use_fake_user = True
            copies.append(material)
            material.name = name
            _scale_roughness(material, factor)
        for (mesh, slot, _, _, _), material in zip(pending, copies):
            mesh.materials[slot] = material
    except Exception:
        for (mesh, slot, source, _, _), material in zip(pending, copies):
            if mesh.materials[slot] == material:
                mesh.materials[slot] = source
            bpy.data.materials.remove(material)
        raise

    return {
        "materials_applied": [material.name for material in copies],
        "roughness_factors": {name: factor for _, _, _, name, factor in _FINISHES},
        "notes": "Existing paired shell and upper strip. Provisional sheen for grazing-light review.",
    }
