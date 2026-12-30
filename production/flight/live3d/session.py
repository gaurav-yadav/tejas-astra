"""Run only on an isolated preview copy, via the Phase 4 launcher."""
import json
import sys
import time
import traceback
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import Rig
from receiver import Receiver
from views import VIEWS, view

args = sys.argv[sys.argv.index('--') + 1:]
folder = Path(args[0]).resolve()
rig = Rig()
assert rig.path.parent == folder
reader = Receiver(rig, folder, '--observe' in args)
revision = rig.path.name.removesuffix('-live.blend')


class TJ_OT_Frame(bpy.types.Operator):
    bl_idname = 'tj.frame'
    bl_label = 'Frame ' + revision
    preset: bpy.props.StringProperty()

    def execute(self, context):
        view(context.area, self.preset)
        return {'FINISHED'}


class TJ_OT_Roller(bpy.types.Operator):
    bl_idname = 'tj.roller'
    bl_label = 'Toggle wheel loop'
    bl_description = 'Visual rotation loop with gear down. Hold W in the bench to freeze'

    def execute(self, context):
        reader.roller = not reader.roller
        return {'FINISHED'}


class TJ_PT_Preview(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Tejas'
    bl_label = revision + '   /   Visual preview'

    def draw(self, context):
        layout = self.layout
        box = layout.box()
        box.label(text=reader.status, icon='LINKED' if reader.active else 'UNLINKED')
        box.label(text='Use controls in the browser')
        grid = layout.grid_flow(columns=2, even_columns=True, align=True)
        for name in VIEWS:
            grid.operator('tj.frame', text=name).preset = name
        layout.separator()
        for field in ('pitch', 'roll', 'yaw', 'trim', 'steer', 'throttle', 'brake',
                      'gearTravel', 'canopyTravel', 'airbrakeTravel', 'light'):
            row = layout.row()
            row.label(text=field.replace('Travel','').capitalize())
            row.label(text=f"{rig.state[field]:+.0%}")
        if studio:
            layout.label(text="Wheel loop in browser · W holds")
            return
        layout.operator('tj.roller', text="Stop wheel loop" if reader.roller else "Loop wheels",
                        depress=reader.roller)
        layout.label(text="W holds loop · gear down only")
        layout.label(text="Illustrative motion only")


def areas():
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                yield area


studio = None
if '--studio' in args:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'studio'))
    from viewport import Studio
    if revision == "V82":
        from seat_views import register
        register(rig)
    elif revision == "V83":
        from cabin_views import register
        register(rig)
    elif revision == "V84":
        from station_views import register
        register(rig)
    elif revision == "V85":
        from detail85_views import register
        register(rig)
    elif revision == "V86":
        from edge86_views import register
        register(rig)
    elif revision == "V87":
        from flank87_views import register
        register(rig)
    elif revision == "V88":
        from web88_views import register
        register(rig)
    elif revision == "V89":
        from relief89_views import register
        register(rig)
    elif revision == "V90":
        from arch90_views import register
        register(rig)
    elif revision == "V91":
        from sight91_views import register
        register(rig)
    elif revision == "V92":
        from deck92_views import register
        register(rig)
    elif revision == "V93":
        from sill93_views import register
        register(rig)
    studio = Studio(rig, reader, areas)


def configure():
    for cls in (TJ_OT_Frame, TJ_OT_Roller, TJ_PT_Preview):
        bpy.utils.register_class(cls)
    for area in areas():
        space = area.spaces.active
        space.overlay.show_overlays = False
        space.shading.type = 'SOLID'
        space.shading.light = 'STUDIO'
        space.shading.studio_light = 'paint.sl'
        space.shading.background_type = 'VIEWPORT'
        space.shading.background_color = (.022, .038, .051)
        space.show_region_toolbar = False
        space.shading.color_type = 'MATERIAL'
        space.shading.show_cavity = True
        space.shading.cavity_type = 'WORLD'
        space.shading.show_specular_highlight = True
        space.show_region_ui = True
        studio.frame(area) if studio else view(area, "Exterior")
    bpy.context.workspace.status_text_set('Tejas Mk1   /   Switch to the browser for inputs   •   N sidebar → Tejas for views')
    bpy.data.objects['Studio • matte sweep'].hide_set(True)


def update():
    try:
        if Path(bpy.data.filepath).resolve() != rig.path:
            return None
        prior = reader.status, reader.seq
        reader.tick()
        if studio:
            studio.tick()
        if prior != (reader.status, reader.seq):
            for area in areas():
                area.tag_redraw()
        if reader.ended:
            if reader.diagnostics:
                bpy.ops.wm.quit_blender()
            return None
        return 1/48
    except Exception:
        traceback.print_exc()
        return None


if bpy.app.background:
    # Command-line validation uses exactly the same receiver as the viewport.
    (folder / 'ready').write_text("background")
    while not reader.ended and not (folder / 'stop').exists():
        if time.monotonic() - reader.seen > 60:
            raise TimeoutError("Preview publisher timed out")
        reader.tick()
        if studio:
            studio.tick()
        time.sleep(1/48)
else:
    configure()
    def select_tab():
        for area in areas():
            if studio:
                studio.frame(area)
                continue
            view(area, 'Exterior')
            for region in area.regions:
                if region.type == 'UI' and hasattr(region, "active_panel_category"):
                    region.active_panel_category = 'Tejas'
                    region.tag_redraw()
    bpy.app.timers.register(select_tab, first_interval=.7)
    bpy.app.timers.register(update)
    if reader.diagnostics and not studio:
        def capture_viewport():
            window = bpy.context.window_manager.windows[0]
            area = max(areas(), key=lambda area: area.width * area.height)
            with bpy.context.temp_override(window=window, area=area):
                bpy.ops.screen.screenshot_area(filepath=str(folder / 'screen.png'))
                (folder / 'screen.png').replace(folder / 'viewport.png')
        bpy.app.timers.register(capture_viewport, first_interval=3)
    (folder / 'ready').write_text("viewport")
