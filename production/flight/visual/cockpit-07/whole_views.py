"""Exterior comparisons on disposable V80 inputs or the reopened Phase 7 assembly."""
from pathlib import Path
import hashlib
import json
import math
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector
from shared import bpy, source, out, sha, protect, apply, expected
import assemble

# Frame, focus, direction toward camera, horizontal field width at focus, tank pair.
SHOTS = {
    "parked": (1, (-.4, 0, 1.94), (.70, 1, .31), 15.65, False),
    "raised": (73, (-.18, 0, 2.0), (.35, -1, .23), 16.2, False),
    "sill": (73, (3.08, .07, 2.68), (-.87, 1, .66), 4.28, False),
    "doors": (289, (-.36, 0, 1.7), (.09, -.52, -1), 17.1, True),
    "clean": (337, (-1.2, 0, 1.7), (-.85, -1, .8), 16.9, False),
    "brakes": (601, (-3.52, 0, 2.23), (-1, .62, .46), 10.9, False),
}


def main():
    name, tag, width, samples, *jobs = sys.argv[sys.argv.index("--")+1:]
    jobs = jobs or list(SHOTS)
    if not (name in {"source", "controls", "saved"} and re.fullmatch("[a-zA-Z0-9_-]+", tag)
            and 320 <= int(width) <= 3840 and 1 <= int(samples) <= 512
            and len(set(jobs)) == len(jobs) and set(jobs) <= SHOTS.keys()):
        raise ValueError("Expected source, controls or saved, a new tag, width, samples and optional views.")
    path = out / (tag + "-" + name)
    if path.resolve() != path or path.exists() or path.is_symlink():
        raise ValueError("Use a fresh local tag")
    assemble.inputs()
    model = source
    if name == "controls":
        apply("controls")
    if name == "saved":
        assemble.check_saved(assemble.OUTPUT)
        model = assemble.OUTPUT / assemble.AIRCRAFT
        bpy.ops.wm.open_mainfile(filepath=str(model), load_ui=False, use_scripts=False)
    digest = sha(model)
    if not Path(bpy.data.filepath).samefile(model) or bpy.data.libraries:
        raise ValueError("Unexpected input or linked library")
    path.mkdir()
    scene = bpy.context.scene
    render, cycles = scene.render, scene.cycles
    for marker in scene.timeline_markers:
        marker.camera = None
    render.engine = "CYCLES"
    render.resolution_percentage = 100
    render.resolution_x, render.resolution_y = int(width), round(int(width)*9/16)
    render.pixel_aspect_x = render.pixel_aspect_y = 1
    render.image_settings.file_format = "PNG"
    render.image_settings.color_mode, render.image_settings.color_depth = "RGB", "8"
    render.film_transparent = render.use_motion_blur = render.use_stamp = False
    render.use_compositing = render.use_sequencer = False
    render.use_persistent_data = True
    cycles.device, cycles.samples, cycles.seed = "CPU", int(samples), 45
    cycles.use_animated_seed = False
    cycles.use_denoising, cycles.use_adaptive_sampling = True, True
    cycles.adaptive_threshold, cycles.max_bounces = .012, 6
    root = scene.objects["TJ • Root"]
    layer = bpy.context.view_layer
    tanks = layer.layer_collection.children["01  •  Tejas Mk1"].children["10  |  Tank pair"]
    # Only in this disposable session. Align the presentation floor to each
    # new camera as in production/assembly/views.py. Keep the aircraft animation.
    floor = scene.objects["Studio • matte sweep"]
    floor.animation_data_clear()
    floor.location.z = 0.
    for obj in scene.objects:
        if obj.name.startswith("Backdrop · "):
            obj.hide_render = True
    camera = bpy.data.objects.new("Whole aircraft", bpy.data.cameras.new("Desk review"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.sensor_width, camera.data.lens = 36, 70
    camera.data.sensor_fit, camera.data.clip_end = "HORIZONTAL", 280
    camera.data.dof.use_dof = False
    fill = bpy.data.objects.new("Exterior review", bpy.data.lights.new("Exterior fill", "SUN"))
    scene.collection.objects.link(fill)
    fill.data.energy, fill.data.angle = 1.6, .39
    code = sha(Path(__file__))
    for job in jobs:
        frame, point, ray, span, paired = SHOTS[job]
        scene.frame_set(frame)
        tanks.exclude = not paired
        floor.hide_render = job in {"clean", "doors"}
        layer.update()
        for side in "LR":
            if scene.objects["SM_TJ_TankShell_" + side].visible_get(view_layer=layer) != paired:
                raise ValueError("Wrong optional configuration")
        world = root.matrix_world
        focus = world @ Vector(point)
        direction = (world.to_3x3() @ Vector(ray)).normalized()
        camera.location = focus + direction * span * camera.data.lens / camera.data.sensor_width
        floor.rotation_euler.z = math.atan2(direction.x, -direction.y)
        camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        fill.rotation_euler = (camera.rotation_euler.to_matrix() @ Vector((-.51, .64, 1))).to_track_quat("Z", "Y").to_euler()
        layer.update()
        assert scene.camera == camera
        size = [render.resolution_x, render.resolution_y]
        state = dict(view=job, pose=SHOTS[job], frame=frame, paired=paired, size=size, renderer=render.engine,
                     blender=bpy.app.version_string, device=cycles.device, samples=cycles.samples, seed=cycles.seed,
                     camera=[list(row) for row in camera.matrix_world], lens=camera.data.lens, world=scene.world.name,
                     lights=sorted((o.name, list(o.rotation_euler), o.data.energy, list(o.data.color))
                                   for o in scene.objects if o.type == "LIGHT" and not o.hide_render),
                     floor=[floor.hide_render, list(floor.rotation_euler)], sourceScript=code)
        stamp = hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()
        image = path / (job + ".png")
        render.filepath = str(image)
        started = time.monotonic()
        if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
            raise RuntimeError(job)
        elapsed = round(time.monotonic()-started, 2)
        record = dict(source=expected, model=digest, revision=name, recipe=stamp,
                      sha256=sha(image), settings=state, elapsed=elapsed)
        with (path / (job + ".json")).open("x", encoding="utf-8") as log:
            json.dump(record, log, indent=2)
        print("DONE", name, job, elapsed, flush=True)
    protect()
    if sha(model) != digest or sha(Path(__file__)) != code:
        raise RuntimeError("Render input changed")


if __name__ == "__main__":
    main()
