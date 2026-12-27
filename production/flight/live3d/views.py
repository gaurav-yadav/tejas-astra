"""Framing presets shared by the live viewport and the evidence renderer."""
from mathutils import Vector

# Focus, eye direction, horizontal extent for a wide view.
VIEWS = {
    "Exterior": ((-.35, 0, 1.9), (.74, 1, .41), 16.5),
    "Trailing edges": ((-4.6, 0, 1.76), (-1, -.04, .28), 9.8),
    "Tail": ((-5.68, 0, 3.5), (-1, -.53, .46), 4.65),
    "Canopy": ((3.1, -.2, 2.69), (.93, .65, .51), 4.5),
    "Air brakes": ((-4.59, 0, 2.45), (-.91, -.3, .64), 4.7),
    "Underside": ((.45, 0, 1.1), (.13, -.46, -1), 10.4),
    "Nose wheels": ((2.75, 0, .86), (1, -.52, -.14), 4.2),
    "Main wheels": ((-1.48, .05, 1.0), (-.49, 1, -.65), 5.6),
    "Nose bay": ((3.3, 0, 1.0), (.14, 1, -.68), 4.3),
    "Canopy hinge": ((3.05, -.4, 2.7), (-.84, -1, .42), 4.65)
}


def frame(name):
    target, direction, width = VIEWS[name]
    return Vector(target), (-Vector(direction)).to_track_quat("-Z", "Y"), width


def view(area, name):
    space = area.spaces.active
    target, rotation, width = frame(name)
    region = space.region_3d
    region.view_perspective = 'ORTHO'
    region.view_rotation = rotation
    # Blender draws sidebars over the view. Centre the subject in the free area.
    sidebar = next((r.width for r in area.regions if r.type == 'UI'), 0) if space.show_region_ui else 0
    w, h = max(area.width, 1), max(area.height, 1)
    fraction = min(.6, sidebar/w)
    scale = max(max(w,h) / (w*(1-fraction)), max(w,h) / (h*1.72))
    region.view_distance = width * space.lens / 72 * scale
    region.view_location = target + rotation @ Vector((width*scale*sidebar/max(w,h)*.5,0,0))
    area.tag_redraw()
