"""Isolate the unbound fin-base attribute on a disposable V80. No save or bake."""
from pathlib import Path
import json
import re
import sys

import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shared import bpy, expected, out, protect, sha
from map_report import check_fin

ATTRIBUTE = "TJ_BrakeOverlap"
SIZE = (1200, 408)


def read(path):
    image = bpy.data.images.load(str(path), check_existing=False)
    try:
        raw = np.empty((SIZE[1], SIZE[0], 4), dtype=np.float32)
        if tuple(image.size) != SIZE or not image.is_float or image.channels != 4:
            raise ValueError("Expected a floating-point RGBA pass")
        image.pixels.foreach_get(raw.ravel())
        if not np.isfinite(raw).all():
            raise ValueError("Nonfinite emission")
        return raw
    finally:
        bpy.data.images.remove(image)


def compare(a, b, c, covered):
    """Original, explicit zero and positive control. Ignore antialiased edges."""
    mask = (a[:, :, 3] > .999) & covered
    if (mask.sum() < 20000 or not np.array_equal(a[:, :, 3], b[:, :, 3])
            or not np.array_equal(a[:, :, 3], c[:, :, 3])):
        raise ValueError("Insufficient coverage or visibility changed")
    original, zero, one = (v[mask, :3] for v in (a, b, c))
    def stats(other):
        diff = np.abs(original - other).max(axis=1)
        return dict(maxAbs=float(diff.max()), overOneMillionth=int((diff > 1e-6).sum()))
    return dict(pixels=int(mask.sum()), minimum=float(original.min()), maximum=float(original.max()),
                zero=stats(zero), one=stats(one))


def main():
    tag, = sys.argv[sys.argv.index("--")+1:]
    folder = out / tag
    if not re.fullmatch("[A-Za-z0-9_-]+", tag) or folder.resolve() != folder or folder.is_symlink():
        raise ValueError("Use a new local tag")
    scene = bpy.context.scene
    scene.frame_set(1)
    part = scene.objects["SM_TJ_FinBase"]
    material = part.material_slots[0].material
    users = [obj for obj in scene.objects if any(s.material == material for s in obj.material_slots)]
    if (users != [part] or ATTRIBUTE in part.data.attributes or bpy.data.libraries
            or material.name != "M_TJ_V11End_V10Base_Airframe"):
        raise ValueError("Unexpected material assignment or attribute")
    tree = material.node_tree
    attr, = (n for n in tree.nodes if n.type == "ATTRIBUTE" and n.attribute_name == ATTRIBUTE)
    output, = (n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    bsdf, = (n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    factor, = (s for s in attr.outputs if s.type == "VALUE" and s.name == "Factor")
    gates = [link.to_socket for link in factor.links]
    if len(gates) != 3 or any(s.links for s in attr.outputs if s != factor):
        raise ValueError("Unexpected attribute connections")
    constant = tree.nodes.new("ShaderNodeValue").outputs[0]
    light = tree.nodes.new("ShaderNodeEmission")
    tree.links.new(light.outputs[0], output.inputs["Surface"])
    channels = {"Mask": factor}
    for name in ("Base Color", "Roughness", "Normal"):
        link, = bsdf.inputs[name].links
        channels[name] = link.from_socket
    # Map signed world normals onto [0,1] before routing to an emission colour.
    encode = tree.nodes.new("ShaderNodeVectorMath")
    encode.operation = "MULTIPLY_ADD"
    tree.links.new(channels["Normal"], encode.inputs[0])
    encode.inputs[1].default_value = encode.inputs[2].default_value = (.5, .5, .5)
    channels["Normal"] = encode.outputs[0]

    # Preserve occlusion from the four chute-edge slots. Use flat black there so
    # only the target faces light up in the explicit-one mask.
    if ({p.material_index for p in part.data.polygons} != set(range(5)) or
            any(not part.material_slots[i].material.name.startswith("M_TJ_V1_Chute") for i in range(1, 5))):
        raise ValueError("Unexpected chute slots")
    edge = bpy.data.materials.new("Occluder")
    edge.use_nodes = True
    dark = edge.node_tree.nodes.new("ShaderNodeEmission")
    dark.inputs["Color"].default_value = (0, 0, 0, 1)
    edge.node_tree.links.new(dark.outputs[0], edge.node_tree.nodes["Material Output"].inputs["Surface"])
    for slot in list(part.material_slots)[1:5]:
        slot.link, slot.material = "OBJECT", edge
    for obj in scene.objects:
        obj.hide_render = obj != part
    for marker in scene.timeline_markers:
        marker.camera = None
    camera = bpy.data.objects.new("Fin check", bpy.data.cameras.new("Fin view"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type, camera.data.ortho_scale, camera.data.sensor_fit = "ORTHO", 4.3, "HORIZONTAL"
    r, cy = scene.render, scene.cycles
    r.engine, r.film_transparent, r.use_persistent_data = "CYCLES", True, True
    r.resolution_x, r.resolution_y = SIZE
    r.pixel_aspect_x = r.pixel_aspect_y = 1
    r.resolution_percentage = 100
    r.use_motion_blur = r.use_stamp = r.use_compositing = r.use_sequencer = False
    r.image_settings.file_format = "OPEN_EXR"
    r.image_settings.color_mode, r.image_settings.color_depth = "RGBA", "32"
    r.image_settings.exr_codec = "ZIP"
    cy.device, cy.seed, cy.samples, cy.max_bounces = "CPU", 45, 1, 0
    cy.use_denoising = cy.use_adaptive_sampling = cy.use_animated_seed = False
    root = scene.objects["TJ • Root"].matrix_world
    folder.mkdir()
    report = dict(source=expected, attribute=ATTRIBUTE, material=material.name, object=part.name,
                  blender=bpy.app.version_string, size=list(SIZE), script=sha(Path(__file__)), views={})
    for side, sign in (("port", 1), ("starboard", -1)):
        ray = (root.to_3x3() @ Vector((-.12, sign, .36))).normalized()
        camera.location = root @ Vector((-4.46, 0, 2.58)) + ray * 8
        camera.rotation_euler = (-ray).to_track_quat("-Z", "Y").to_euler()
        result = report["views"][side] = {}
        covered = None
        for name, socket in channels.items():
            passes = []
            for state in ("original", "zero", "one"):
                constant.default_value = float(state == "one")
                value = factor if state == "original" else constant
                for target in gates:
                    tree.links.new(value, target)
                tree.links.new(value if name == "Mask" else socket, light.inputs["Color"])
                path = folder / f"{side}.{name.replace(' ', '')}.{state}.exr"
                r.filepath = str(path)
                if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
                    raise RuntimeError("Could not render the fin")
                passes.append(read(path))
            if name == "Mask":
                covered = passes[-1][:, :, :3].min(axis=2) > .999
            result[name] = compare(*passes, covered)
            print("FIN", side, name, result[name], flush=True)
    check_fin(report, expected, sha(Path(__file__)))
    protect()
    with (folder / "fin.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
