"""Surface checks on evaluated artwork. No simulator geometry or dynamics."""
from math import radians
from itertools import product

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from geometry import MOVING, INSIDE


def tree(vertices,faces):
    return BVHTree.FromPolygons(vertices,faces,all_triangles=True)


def self_crossings(obj,shape):
    """Check disjoint triangles within each continuous shell, excluding shared vertices."""
    mesh = obj.data
    groups = [[] for _ in shape.solids]
    by_face = {}
    for index,(offset,size,start,count) in enumerate(shape.solids):
        by_face.update(dict.fromkeys(range(start,start+count),index))
    for t in mesh.loop_triangles:
        index = by_face[t.polygon_index]
        first = shape.solids[index][0]
        groups[index].append(tuple(i-first for i in t.vertices))
    conflicts = []
    for index,faces in enumerate(groups):
        offset,size,_,_ = shape.solids[index]
        vertices = [v.co for v in mesh.vertices[offset:offset+size]]
        bvh = tree(vertices,faces)
        intersections = {(min(i,j),max(i,j)) for i,j in bvh.overlap(bvh)
                         if set(faces[i]).isdisjoint(faces[j])}
        if intersections:
            conflicts.append((index,len(intersections),[list(map(list,(faces[a],faces[b])))
                for a,b in sorted(intersections)[:2]]))
    return conflicts


def shape_data(obj):
    m = obj.matrix_world
    return ([m @ v.co for v in obj.data.vertices],[tuple(t.vertices) for t in obj.data.loop_triangles])


def centre_sweep(scene,steps=11):
    """World-space motion as applied in Studio, including its baseline at frame 241."""
    scene.frame_set(241)
    graph = bpy.context.evaluated_depsgraph_get()
    pivot = Matrix.Translation((3.282,0,2.19))
    vertices,faces,owners = [],[],[]
    for name in MOVING:
        xyz,polys = shape_data(scene.objects[name].evaluated_get(graph))
        faces.extend(tuple(i+len(vertices) for i in face) for face in polys)
        vertices.extend(xyz)
        owners.extend([name]*len(polys))
    # Search a box enclosing every angle of the virtual rotation.
    radius = max((v-pivot.translation).length for v in vertices)
    fixed = {}
    for obj in scene.objects:
        if obj.name in MOVING or obj.type!='MESH' or obj.hide_render:
            continue
        target = obj.evaluated_get(graph)
        corners = [target.matrix_world @ Vector(v) for v in target.bound_box]
        if any((min(row)>c+radius or max(row)<c-radius)
               for row,c in zip(zip(*corners),pivot.translation)):
            continue
        points,triangles = shape_data(target)
        if triangles:
            fixed[obj.name] = tree(points,triangles)
    required = {INSIDE+key for key in ('Boot','PanLoop','GripPlinth','Display_centre')}
    if not required <= fixed.keys():
        raise ValueError('Expected the full seat, gaiter and display')
    contacts = {}
    touching = {key:{} for key in MOVING}
    # Bound the joined zone using actual triangles, without treating a
    # projected clearance as a distance or claiming penetration depth.
    local = scene.objects['TJ • Root'].matrix_world.inverted()
    boot = INSIDE+'Boot'
    boot_mesh = scene.objects[boot].data
    if len(boot_mesh.vertices)!=64*17:
        raise ValueError('Recheck the gaiter cross sections')
    touched = {key:[set(),set()] for key in MOVING}
    for pitch,roll in product(np.linspace(-1,1,steps),repeat=2):
        matrix = (pivot @ Matrix.Rotation(radians(13*roll),4,'X') @
                  Matrix.Rotation(radians(-11*pitch),4,'Y') @ pivot.inverted())
        bvh = tree([matrix @ v for v in vertices],faces)
        for key,neighbor in fixed.items():
            pairs = bvh.overlap(neighbor)
            if pairs:
                contacts.setdefault(key,[]).append([round(float(pitch),3),round(float(roll),3)])
                if key==boot:
                    for index,other in pairs:
                        a,b = touched[owners[index]]
                        a.update(faces[index])
                        b.update(boot_mesh.loop_triangles[other].vertices)
                for who in {owners[index] for index,_ in pairs}:
                    hits = touching[who]
                    hits[key] = hits.get(key,0)+1
    zones = {}
    for name,(a,b) in touched.items():
        if not a:
            continue
        heights = [(local @ vertices[i]).z*1000 for i in a]
        zones[name] = dict(boot_rings=[min(b)//64,max(b)//64],
            rest_triangle_z_mm=[round(min(heights),2),round(max(heights),2)])
    scene.frame_set(1)
    return dict(boot_interface=zones,samples=steps*steps,grid=[steps,steps],frame=241,neighbors=sorted(fixed),
                contacts_per_part=touching,
                contacts={k:len(v) for k,v in sorted(contacts.items())},
                first_contact={k:v[0] for k,v in sorted(contacts.items())})


def joins(kit):
    """Check designed interlocking parts in authoring space (model mm).
    Each group must be connected by real surface intersections. This does
    not verify the look of the joins or disallow deliberate internal overlap.
    """
    groups = dict(centre=(*MOVING,INSIDE+'Boot',INSIDE+'GripPlinth'),
                  pad=('SM_TJ_Cushion','SM_TJ_Bolster_L','SM_TJ_Bolster_R',
                       INSIDE+'SideHem_L',INSIDE+'SideHem_R',INSIDE+'PanLoop',INSIDE+'CushionSeam',
                       INSIDE+'LapEdge_L',INSIDE+'LapEdge_R'))
    for side in 'LR':
        groups['strap_'+side] = (INSIDE+'ShoulderWeb_'+side,INSIDE+'LapTab_'+side)
        groups['side_'+side] = (INSIDE+'ConsoleReturn_'+side,)
    if sorted(n for names in groups.values() for n in names)!=sorted(kit.parts):
        raise ValueError('Missing or duplicate seat contact group')
    result = {}
    for group,parts in groups.items():
        solids = []
        for name in parts:
            sh = kit.parts[name]
            for start,size,first,n in sh.solids:
                coords = sh.vertices[start:start+size]
                faces = [[v-start for v in face] for face in sh.faces[first:first+n]]
                solids.append((name,BVHTree.FromPolygons(coords,faces)))
        reached = {0}
        queue = [0]
        while queue:
            obj = solids[queue.pop()][1]
            for j,(_,other) in enumerate(solids):
                if j not in reached and obj.overlap(other):
                    reached.add(j)
                    queue.append(j)
        if len(reached)!=len(solids):
            raise ValueError((group,'Detached',[(j,x[0]) for j,x in enumerate(solids) if j not in reached]))
        result[group] = len(reached)
    return result
