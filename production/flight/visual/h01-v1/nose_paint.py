"""H01-V1 final nose finish at frame 1. Local Mk1 f01134 and 0046.

Provisional linear paint values. Preserve the existing grouped marks from
chin.py and the two strokes on each seat from forward.py.
"""

import bpy


def _seat_faces(mesh):
    # forward._profile builds successive 24-vertex loops. The exposed rim
    # and painted annulus span loops 1 through 6. Stop before the collar
    # and exclude the separate triangular inset on the port mesh.
    bands = {"Edge": [], "Seat": [], "Tick": []}
    for face in mesh.polygons:
        if min(face.vertices) < 24 or max(face.vertices) >= 7 * 24:
            continue
        finish = mesh.materials[face.material_index].name
        key = finish.removeprefix("M_TJ_V1_Cheek")
        if key not in bands or len(face.vertices) != 4:
            raise ValueError((mesh.name, face.index, finish))
        bands[key].append(face)
    if {key: len(group) for key, group in bands.items()} != {
        "Edge": 24, "Seat": 92, "Tick": 4
    }:
        raise ValueError((mesh.name, "unexpected cheek rings"))
    return bands


def apply():
    scene = bpy.context.scene
    if scene.frame_current != 1 or scene.frame_subframe:
        raise ValueError("Nose paint requires frame 1")

    panel_name = "M_TJ_V1_NosePanel"
    seat_name = "M_TJ_V1_VaneSeat"
    if panel_name in bpy.data.materials or seat_name in bpy.data.materials:
        raise ValueError("Nose paint already present")

    # Validate both sides before making local copies. The original door
    # shader also serves other covers, and CheekSeat lines the port inset.
    source = bpy.data.materials["M_TJ_DoorPaint"]
    if source.node_tree.nodes["Color"].type != 'RGB':
        raise ValueError("Expected editable door pigment")
    targets = []
    for side in "LR":
        door = scene.objects["SM_TJ_FrontDoor_" + side]
        cheek = scene.objects["SM_TJ_V1_Cheek_" + side]
        if door.data.users != 1 or cheek.data.users != 1:
            raise ValueError((side, "shared nose mesh"))
        if door.material_slots[0].link != 'DATA' or door.data.materials[0] != source:
            raise ValueError((door.name, "unexpected exterior paint"))
        targets.append((door, cheek, _seat_faces(cheek.data)))

    # Lift the grey under the nose shadow while retaining the satin graph.
    panel = source.copy()
    panel.name = panel_name
    panel.diffuse_color = (.39, .445, .465, 1)
    panel.node_tree.nodes["Color"].outputs[0].default_value = panel.diffuse_color

    seat = bpy.data.materials["M_TJ_V1_CheekSeat"].copy()
    seat.name = seat_name
    seat.diffuse_color = (.181, .227, .242, 1)
    shader = seat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = seat.diffuse_color

    notes = {}
    for door, cheek, bands in targets:
        door.data.materials[0] = panel
        mesh = cheek.data
        seat_slot = len(mesh.materials)
        mesh.materials.append(seat)
        for face in bands["Seat"]:
            face.material_index = seat_slot
        for group in bands.values():
            for face in group:
                face.use_smooth = True
        mesh.update()
        notes[door.name] = dict(material=panel.name, slot=0)
        notes[cheek.name] = dict(material=seat.name, slot=seat_slot,
                                 painted=len(bands["Seat"]),
                                 smoothed=sum(map(len, bands.values())))
    return notes
