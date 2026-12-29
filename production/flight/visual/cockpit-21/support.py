"""Look for missing or unintended contacts in the saved V88 seat and footwell."""
from unittest.mock import patch
import bpy
from mathutils import Vector

import vacant as spec
from vacant import require
from check_detail import contacts,bonds,c08


def observed(scene):
    """Track inherited faces independently of the doubled end and the dark backing."""
    scene.frame_set(1)
    deps=bpy.context.evaluated_depsgraph_get()
    local=scene.objects['TJ • Root'].matrix_world.inverted()
    lap=spec.prior.previous.upper.lap().parts[spec.TAB]
    start=len(lap.faces)
    subjects={}
    for name in spec.NAMES:
        obj=scene.objects[name].evaluated_get(deps)
        subjects[name]=(contacts.surface(obj,local),[t.polygon_index for t in obj.data.loop_triangles])
    inherited={name:{} for name in subjects}
    extra={}
    for ref in scene.objects:
        if ref.type not in ('MESH','CURVE') or ref.hide_render:
            continue
        obj=ref.evaluated_get(deps)
        transform=local@obj.matrix_world
        box=contacts.bounds([transform@Vector(v) for v in obj.bound_box])
        nearby={name:(tree,owners) for name,((bounds,tree),owners) in subjects.items()
                if name!=ref.name and contacts.overlaps(bounds,box)}
        if not nearby:
            continue
        mesh=obj.to_mesh()
        try:
            if not mesh or not mesh.loop_triangles:
                continue
            other=bonds.tree([transform@v.co for v in mesh.vertices],
                             [tuple(t.vertices) for t in mesh.loop_triangles])
            for name,(tree,owners) in nearby.items():
                prior=[]
                new=[]
                for i,j in sorted(tree.overlap(other)):
                    item=owners[i],mesh.loop_triangles[j].polygon_index
                    (new if name==spec.TAB and item[0]>=start else prior).append(item)
                if prior:
                    inherited[name][ref.name]=dict(count=len(prior),faces=c08.md(prior))
                if new:
                    extra[ref.name]=dict(count=len(new),faces=c08.md(new))
        finally:
            obj.to_mesh_clear()
    return dict(inherited=inherited,additional=extra)


def fixed(scene,shapes):
    groups={'gaiter':bonds.GROUPS['boot'],
            'strap':(['SM_TJ_In_ShoulderWeb_L'],[spec.TAB])}
    with patch.object(bonds,'GROUPS',groups):
        result=bonds.attached(scene,shapes)
    require(result['strap']['solid_count']==7 and result['gaiter']['solid_count']==1,
            'attachment coverage')
    return result


def lap_contacts(scene,shape):
    """Check each new piece against the saved older geometry and the other seat surfaces."""
    scene.frame_set(1)
    graph=bpy.context.evaluated_depsgraph_get()
    local=scene.objects['TJ • Root'].matrix_world.inverted()

    def evaluated(name):
        return scene.objects[name].evaluated_get(graph)

    roles=('bar','neck','disc','curl','web return','fold','backing')
    solids=dict(zip(roles,[entry for name,entry in bonds.components(evaluated(spec.TAB),shape,local)],
                    strict=True))
    solids.update({name:contacts.surface(evaluated(name),local) for name in
                   ('SM_TJ_In_ShoulderWeb_L','SM_TJ_In_LapEdge_L','SM_TJ_Cushion')})
    hits={}
    for name in ('fold','backing'):
        box,tree=solids[name]
        found={}
        for key,(other,target) in solids.items():
            if name!=key and contacts.overlaps(box,other):
                points=sorted(tree.overlap(target))
                if points:
                    found[key]=len(points)
        hits[name]=found
    return hits
