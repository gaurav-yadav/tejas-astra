"""Sample visual contact on the reopened V83 and its existing canopy animation."""
from collections import defaultdict

import bpy
from mathutils import Vector

from integrate import require
import seat_contact


def bounds(points):
    return [(min(row),max(row)) for row in zip(*points)]


def overlaps(a,b):
    return all(hi>=left and lo<=right for (lo,hi),(left,right) in zip(a,b,strict=True))


def surface(obj,local):
    matrix = local @ obj.matrix_world
    points = [matrix @ v.co for v in obj.data.vertices]
    faces = [tuple(t.vertices) for t in obj.data.loop_triangles]
    return bounds(points),seat_contact.tree(points,faces)


def joins(scene,parts):
    """Follow connected evaluated triangles from retained seat and sill surfaces."""
    scene.frame_set(1)
    graph = bpy.context.evaluated_depsgraph_get()
    local = scene.objects['TJ • Root'].matrix_world.inverted()
    groups = dict(upper=(['SM_TJ_Seat','SM_TJ_Headrest','SM_TJ_Cushion'] +
                         ['SM_TJ_Bolster_'+s for s in 'LR'] +
                         ['SM_TJ_In_ShoulderWeb_'+s for s in 'LR']))
    for side in 'LR':
        groups['strap_'+side] = ['SM_TJ_In_ShoulderWeb_'+side]
        groups['ledge_'+side] = ['SM_TJ_Sill_'+side]

    grouped = defaultdict(dict)
    for name,shape in parts.items():
        group = ('ledge_'+name[-1] if name.startswith('SM_TJ_In_SillLiner_') else
                 'strap_'+name[-1] if name.startswith('SM_TJ_In_LapTab_') else 'upper')
        obj = scene.objects[name].evaluated_get(graph)
        matrix = local @ obj.matrix_world
        points = [matrix @ v.co for v in obj.data.vertices]
        pieces = [[] for _ in shape.solids]
        owners = [i for i,(_,_,_,count) in enumerate(shape.solids) for _ in range(count)]
        for t in obj.data.loop_triangles:
            piece = owners[t.polygon_index]
            offset = shape.solids[piece][0]
            pieces[piece].append([k-offset for k in t.vertices])
        for i,(offset,size,_,_) in enumerate(shape.solids):
            vertices = points[offset:offset+size]
            grouped[group][name+'#'+str(i)] = bounds(vertices),seat_contact.tree(vertices,pieces[i])
    require(set(groups)==set(grouped),'Incomplete contact groups')
    summary = {}
    for group,anchors in groups.items():
        queue = [surface(scene.objects[key].evaluated_get(graph),local) for key in anchors]
        links = grouped[group]
        count = len(links)
        while queue and links:
            box,tree = queue.pop()
            for key,(other,part) in list(links.items()):
                if overlaps(box,other) and tree.overlap(part):
                    queue.append(links.pop(key))
        require(not links,(group,'Detached surfaces',sorted(links)))
        summary[group] = dict(solid_count=count,anchors=anchors)
    return summary


def canopy(scene,names):
    """Walk the 48-frame opening in half frames. Test visible moving meshes only."""
    scene.frame_set(25)
    graph = bpy.context.evaluated_depsgraph_get()
    root = scene.objects['TJ • Root']
    local = root.matrix_world.inverted()
    fixed = {key:surface(scene.objects[key].evaluated_get(graph),local) for key in names}
    cap = scene.objects['CTRL_TJ_Canopy']
    moving = sorted(o.name for o in cap.children_recursive if o.type=='MESH' and not o.hide_render)
    require({'SM_TJ_Canopy','SM_TJ_CapEdgeDetails_L','SM_TJ_CanopyArchLiner'}<=set(moving),'Canopy set')
    points = set()
    hits = defaultdict(list)
    for step in range(97):
        frame = 25+step//2
        sub = (step%2)/2
        scene.frame_set(frame,subframe=sub)
        graph = bpy.context.evaluated_depsgraph_get()
        local = root.matrix_world.inverted()
        points.add(tuple(round(v,6) for row in local @ cap.matrix_world for v in row))
        for name in moving:
            obj = scene.objects[name].evaluated_get(graph)
            mm = local @ obj.matrix_world
            box = bounds([mm @ Vector(c) for c in obj.bound_box])
            near = {key:bvh for key,(other,bvh) in fixed.items() if overlaps(box,other)}
            if not near:
                continue
            _,tree = surface(obj,local)
            for key,bvh in near.items():
                if tree.overlap(bvh):
                    hits[(name,key)].append(frame+sub)
    scene.frame_set(1)
    require(len(points)>48,'Check canopy motion')
    require(not hits,('Canopy overlap',[(k,v[:4],len(v)) for k,v in hits.items()]))
    return dict(first=25,last=73,increment=.5,samples=97,unique_rounded_poses=len(points),
                moving=moving,fixed=sorted(fixed),overlaps=0)
