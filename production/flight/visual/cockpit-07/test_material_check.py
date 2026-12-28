"""Small in-memory shader graphs. No Blender or image files required."""
import json
import unittest
from types import SimpleNamespace as Obj
from unittest.mock import Mock, patch

from material_check import audit, image_info, shader


class Inputs(dict):
    def __iter__(self):
        return iter(self.values())


class RNA:
    def as_pointer(self):
        return id(self)


class Socket(RNA):
    def __init__(self, identifier):
        self.identifier, self.links = identifier, []

    @property
    def is_linked(self):
        return bool(self.links)


class Node(RNA):
    def __init__(self, kind, *inputs, name=None, **attrs):
        self.type, self.name = kind, name or kind
        self.inputs = Inputs((key, Socket(key)) for key in inputs)
        self.mute, self.internal_links = False, []
        self.__dict__.update(attrs)

    def feed(self, key, source, output="Color", *, muted=False, valid=True):
        socket = Socket(output)
        self.inputs[key].links.append(Obj(from_node=source, from_socket=socket,
                                          is_muted=muted, is_valid=valid))
        return socket


def sample(name, uv=None, image="Sheet"):
    node = Node("TEX_IMAGE", "Vector", name=name, image=Obj(name=image))
    if uv is not None:
        node.feed("Vector", Node("UVMAP", uv_map=uv, from_instancer=False), "UV")
    return node


def material(*sources):
    root = Node("OUTPUT_MATERIAL", *range(len(sources)), is_active_output=True)
    for index, (node, output) in enumerate(sources):
        root.feed(index, node, output)
    return Obj(name="Paint", node_tree=Obj(name="Main", nodes=[root]))


class Mapping(unittest.TestCase):
    def test_same_image_distinct_maps_and_reachable_outputs(self):
        trim, edge = sample("Trim", "TrimMap"), sample("Edge", "EdgeMap")
        tangent = Node("TANGENT", direction_type="UV_MAP", uv_map="TangentMap")
        mat = material((trim, "Color"), (edge, "Alpha"), (trim, "Alpha"),
                       (trim, "Color"), (tangent, "Tangent"))
        mat.node_tree.nodes.append(sample("Disconnected", "Ignored"))
        result = shader(mat)
        self.assertEqual(result["family"], "image")
        self.assertEqual(result["images"], ["Sheet"])
        self.assertEqual(result["named_uv"], ["EdgeMap", "TangentMap", "TrimMap"])
        self.assertEqual([(s["node"], s["named_uv"], s["outputs"]) for s in result["image_nodes"]],
                         [("Edge", ["EdgeMap"], ["Alpha"]), ("Trim", ["TrimMap"], ["Alpha", "Color"])])

    def test_default_other_and_unresolved(self):
        coord = Node("TEX_COORD", object=None)
        uv, obj = sample("UV"), sample("Object")
        uv.feed("Vector", coord, "UV")
        obj.feed("Vector", coord, "Object")
        broken = sample("Broken")
        broken.feed("Vector", coord, "UV", muted=True)
        broken.feed("Vector", coord, "Generated", valid=False)
        env = Node("TEX_ENVIRONMENT", "Vector", image=Obj(name="Sky"))
        nodes = [sample("Implicit"), sample("Blank", ""), uv, obj, broken, env]
        report = shader(material(*[(n, "Color") for n in nodes]))
        rows = {s["node"]: s for s in report["image_nodes"]}
        self.assertEqual(sorted(k for k, s in rows.items() if s["active_uv"]), ["Blank", "Implicit", "UV"])
        self.assertFalse(rows["Implicit"]["vector_linked"])
        self.assertTrue(rows["Blank"]["vector_linked"])
        self.assertEqual(rows["Object"]["other_sources"], ["TEX_COORD.Object"])
        self.assertEqual(rows["TEX_ENVIRONMENT"]["other_sources"], ["environment_coordinates"])
        self.assertEqual([k for k, s in rows.items() if s["unresolved"]], ["Broken"])

    def test_indirect_and_muted_bypass(self):
        mapping = Node("MAPPING", "Vector", "Location")
        mapping.feed("Vector", Node("UVMAP", uv_map="Base", from_instancer=False), "UV")
        mapping.feed("Location", sample("Offset", "OffsetMap"), "Color")
        muted = Node("VECTOR_ROTATE", "Vector", "Axis", mute=True)
        muted.feed("Vector", mapping, "Vector")
        muted.feed("Axis", sample("Unused", "UnusedMap"), "Alpha")
        reroute = Node("REROUTE", "Input")
        out = reroute.feed("Input", muted, "Vector")
        muted.internal_links.append(Obj(from_socket=muted.inputs["Vector"], to_socket=out))
        coat = sample("Coat")
        coat.feed("Vector", reroute, "Output")
        result = shader(material((coat, "Color")))
        coat, offset = result["image_nodes"]
        self.assertEqual(coat["transforms"], ["MAPPING"])
        self.assertEqual(coat["other_sources"], ["TEX_IMAGE.Color"])
        self.assertEqual(coat["named_uv"], ["Base"])
        self.assertEqual(offset["named_uv"], ["OffsetMap"])
        self.assertEqual(result["named_uv"], ["Base", "OffsetMap"])

    def test_partial_mapping_and_unconnected_group_input(self):
        end = Node("GROUP_OUTPUT", "Result", is_active_output=True)
        end.feed("Result", Node("GROUP_INPUT"), "Map")
        inactive = Node("GROUP_OUTPUT", "Result", is_active_output=False)
        inactive.feed("Result", sample("Ignored", "Wrong"))
        tree = Obj(name="Pass", nodes=[end, inactive], animation_data=Obj(nla_tracks=[1]))
        group = Node("GROUP", "Map", node_tree=tree)
        mapping = Node("MAPPING", "Vector", "Scale")
        mapping.feed("Scale", Node("TEX_COORD", object=None), "Generated")
        a, b = sample("Group"), sample("Scaled")
        a.feed("Vector", group, "Result")
        b.feed("Vector", mapping, "Vector")
        report = shader(material((a, "Color"), (b, "Color")))
        self.assertEqual(report["animated_trees"], ["Pass"])
        self.assertFalse(report["active_uv"])
        self.assertEqual(report["named_uv"], [])
        first, second = report["image_nodes"]
        self.assertTrue(first["unresolved"])
        self.assertTrue(second["unresolved"])
        self.assertEqual(second["other_sources"], ["TEX_COORD.Generated"])

    def test_group_instances_and_animation(self):
        tex = sample("Inside")
        tex.feed("Vector", Node("GROUP_INPUT"), "Map")
        end = Node("GROUP_OUTPUT", "Paint", "Mask", "Spare", is_active_output=True)
        end.feed("Paint", tex)
        end.feed("Mask", tex, "Alpha")
        end.feed("Spare", sample("Ignored", "Wrong"))
        tree = Obj(name="Shared", nodes=[end], animation_data=Obj(action=None, drivers=[1]))
        a, b = [Node("GROUP", "Map", "Spare", name=k, node_tree=tree) for k in ("A", "B")]
        for group in (a, b):
            group.feed("Map", Node("UVMAP", uv_map=group.name, from_instancer=False), "UV")
            group.feed("Spare", sample("Unused", "Wrong"))
        mat = material((b, "Mask"), (a, "Paint"))
        mat.node_tree.animation_data = Obj(action=Obj(name="Glow"))
        report = shader(mat)
        mat.node_tree.nodes[0].inputs = Inputs(reversed(mat.node_tree.nodes[0].inputs.items()))
        self.assertEqual(json.dumps(report), json.dumps(shader(mat)))
        self.assertEqual(report["animated_trees"], ["Main", "Shared"])
        self.assertEqual(report["named_uv"], ["A", "B"])
        self.assertEqual([(s["groups"], s["named_uv"], s["outputs"]) for s in report["image_nodes"]],
                         [(["A"], ["A"], ["Color"]), (["B"], ["B"], ["Alpha"])])


class Inventory(unittest.TestCase):
    def test_face_ownership_and_image_metadata(self):
        paint = material((sample("Coat", "Trim"), "Alpha"))
        spare = material((sample("Unused", image="Other"), "Alpha"))
        spare.name = "Spare"
        mesh = Obj(materials=[spare, spare, Obj(name="Extra", node_tree=None), None],
                   polygons=[Obj(material_index=i) for i in (0, 0, 2)], uv_layers=[], attributes=[])
        obj = Obj(name="Panel", type="MESH", users_collection=[Obj(name="11A")], hide_render=False,
                  visible_get=lambda **kw: True, evaluated_get=lambda graph: obj,
                  to_mesh=lambda **kw: mesh, to_mesh_clear=Mock(),
                  material_slots=[Obj(link="OBJECT", material=paint), Obj(link="DATA")])
        context = Obj(scene=Obj(objects=[obj], frame_current=1), view_layer=Obj(name="Test"),
                      evaluated_depsgraph_get=lambda: None)
        sheet = Obj(name="Sheet", type="IMAGE", source="FILE", packed_files=[1], filepath="",
                    size=(64, 32), colorspace_settings=Obj(name="sRGB"), alpha_mode="CHANNEL_PACKED")
        other = Obj(**vars(sheet))
        other.name, other.filepath = "Other", "//private/art.png"
        bpy = Obj(context=context, app=Obj(version_string="fake"), data=Obj(images=[sheet, other]))
        with patch.dict("sys.modules", bpy=bpy):
            report = audit()
        obj.to_mesh_clear.assert_called_once()
        self.assertNotIn("private", json.dumps(report))
        row, = report["groups"]["cockpit"]
        self.assertEqual(row["unused_slots"], 2)
        self.assertEqual(row["bindings"], [
            dict(slot=0, faces=2, override=True, material="Paint", issues=["missing_uv:Trim"]),
            dict(slot=2, faces=1, override=False, material="Extra")])
        self.assertEqual(set(report["materials"]), {"Paint", "Extra"})
        self.assertEqual(report["images"]["Sheet"], dict(source="FILE", state="packed", packed_files=1,
                         colorspace="sRGB", blank_path=True, size=[64, 32], alpha_mode="CHANNEL_PACKED",
                         alpha_used=True))
        self.assertFalse(report["images"]["Other"]["alpha_used"])
        self.assertFalse(report["images"]["Other"]["blank_path"])
        sheet.packed_files = []
        self.assertEqual(image_info(bpy, sheet)["state"], "missing")


if __name__ == "__main__":
    unittest.main()
