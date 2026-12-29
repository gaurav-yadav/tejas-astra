"""Check the individual disconnected pieces on the evaluated result in Blender."""
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parent/'cockpit-11')]
import controls
import contacts
from controls import forms
from integrate import require
from seat_contact import tree, self_crossings

P = forms.PREFIX
GROUPS = {
    'left': (['SM_TJ_Tub'],[P+'Footwell_L',P+'ToePad_L']),
    'right': (['SM_TJ_Tub'],[P+'Footwell_R',P+'ToePad_R']),
    'tray': ([P+'Sidebox_R',P+'ConsoleReturn_R'],[P+'SidePanel_R',P+'AftBank_R']),
    'left_panel': ([P+'Sidebox_L',P+'ConsoleReturn_L'],[P+'SidePanel_L']),
    'boot': ([P+'GripPlinth'],[P+'Boot']),
    'pan': (['SM_TJ_Seat','SM_TJ_Bolster_L','SM_TJ_Bolster_R'],['SM_TJ_Cushion']),
    'cap': ([P+'CentreGrip'],[P+'GripCap'])
}


def components(obj, shape, local):
    """Piece boundaries come from construction order. Contacts use the saved triangles."""
    require(not self_crossings(obj,shape),'Crossed shell '+obj.name)
    transform = local @ obj.matrix_world
    xyz = [transform @ v.co for v in obj.data.vertices]
    faces = [[] for _ in shape.solids]
    owner = [i for i,(_,_,_,n) in enumerate(shape.solids) for _ in range(n)]
    for tri in obj.data.loop_triangles:
        index = owner[tri.polygon_index]
        offset = shape.solids[index][0]
        faces[index].append(tuple(v-offset for v in tri.vertices))
    for i,(start,size,_,_) in enumerate(shape.solids):
        part = xyz[start:start+size]
        yield obj.name+'#'+str(i), (contacts.bounds(part),tree(part,faces[i]))


def attached(scene, shapes):
    scene.frame_set(1)
    graph = bpy.context.evaluated_depsgraph_get()
    local = scene.objects['TJ • Root'].matrix_world.inverted()
    checks = {}
    lost = {}
    def obj(key):
        return scene.objects[key].evaluated_get(graph)

    require({k for _,group in GROUPS.values() for k in group}==shapes.keys(),'Attachment list')
    for label,(anchors,group) in GROUPS.items():
        links = {}
        for key in group:
            links.update(components(obj(key),shapes[key],local))
        count = len(links)
        queue = [contacts.surface(obj(k),local) for k in anchors]
        while queue and links:
            box,solid = queue.pop()
            for piece,(outer,surface) in list(links.items()):
                if contacts.overlaps(box,outer) and solid.overlap(surface):
                    queue.append(links.pop(piece))
        if links:
            lost[label] = list(links)
        checks[label] = dict(anchors=anchors,parts=group,solid_count=count)
    require(not lost,('Disconnected shells',lost))
    return checks


if __name__=='__main__':
    from integrate import scratch
    require(bpy.app.background and scratch(bpy.data.filepath).is_file(),'Use a local test copy')
    print(attached(bpy.context.scene,controls.parts(*controls.revise())))
