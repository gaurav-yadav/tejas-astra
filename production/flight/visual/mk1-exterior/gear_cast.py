"""V21 maingear finish for the V20 copy. Original V4 shader inputs only.

Mk1 f06408 and 0270 show a light diagonal beside fine dark lines. In 0295
the shaded post has short highlights separated by dark bands. AW 00:14
and 00:25 support the value break across the joint. Tint and sheen are
provisional under the different grades and strong apron reflections.
"""

import bpy


# Linear RGB, metallic, satin roughness, colour spread, roughness spread.
# The broad arm gets a softer reflection than the sleeve. Keep the small
# nickel edges distinct from both paint and the existing polished stripe.
FINISH = {
    "Enamel":  ((.429, .460, .453), .020, .405, .070, .056),
    "LegCast": ((.344, .370, .362), .035, .500, .105, .082),
    "Nickel":  ((.390, .396, .372), .590, .329, .085, .065),
    "Wash":    ((.066, .074, .075), .240, .512, .135, .080),
}

PARTS = (
    "Leg", "Cuff", "Strut", "BrightCore", "MainBand0", "MainBand1", "MainBand2",
    "V4_MainTie", "V4_MainLine", "V4_MainArm", "V4_MainCast",
)


def _ramp(socket):
    # main_face.paint routes weather.grain through these two existing ramps.
    node = socket.links[0].from_node if socket.is_linked else None
    if node is None or node.type != "VALTORGB" or len(node.color_ramp.elements) != 2:
        raise ValueError(f"Unexpected V4 variation on {socket.name}")
    return node.color_ramp.elements


def apply():
    materials = {bpy.data.materials["M_TJ_V4_" + key]: key for key in FINISH}
    allowed = {f"SM_TJ_{part}_{side}" for part in PARTS for side in "LR"}
    owners = {mat: [] for mat in materials}
    permitted = {mat: set() for mat in materials}
    for obj in bpy.data.objects:
        for slot in obj.material_slots:
            if slot.material in materials:
                if obj.name not in allowed or obj.type not in {"MESH", "CURVE"}:
                    raise ValueError(f"Shared main finish on {obj.name}")
                owners[slot.material].append(obj.name)
                permitted[slot.material].update((obj, obj.data))

    # Include indirect users such as orphan meshes and object-linked slots.
    # Validate the whole palette before changing the first socket.
    users = bpy.data.user_map(subset=set(materials))
    edits = {}
    for mat, key in materials.items():
        outside = users[mat] - permitted[mat]
        if outside or not owners[mat]:
            raise ValueError(f"Unexpected users for {mat.name}: {sorted(u.name for u in outside)}")
        inputs = mat.node_tree.nodes["Principled BSDF"].inputs
        if inputs["Metallic"].is_linked:
            raise ValueError(f"Linked metallic on {mat.name}")
        edits[key] = (_ramp(inputs["Base Color"]), _ramp(inputs["Roughness"]),
                      inputs["Metallic"])

    for key, (colors, roughness, metallic) in edits.items():
        rgb, metal, satin, tint, spread = FINISH[key]
        metallic.default_value = metal
        for index, sign in enumerate((-1, 1)):
            colors[index].color = (*(c * (1 + sign * tint) for c in rgb), 1.0)
            value = satin - sign * spread
            roughness[index].color = (value, value, value, 1.0)

    return {"materials": {mat.name: sorted(names) for mat, names in owners.items()},
            "references": ["f06408", "0270", "0295", "AW_00-14", "AW_00-25"],
            "provisional": "Paint value and satin variation in shade."}
