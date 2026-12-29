"""First-hit sampling of the two fixed console banks in the five fitted eyes and seated views."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

FITTED=('pilot','left','right','lap','instruments')
SIDE=('portIdle','portFull','starboardBank','limitDown','seatGuide')
BANK='SM_TJ_In_AftBank_'
POWER='SM_TJ_In_PowerGrip'


def grid(cam,dx):
    pose=Matrix(cam['pose'])
    rotation,eye=pose.to_3x3(),pose.translation
    width,height=cam['size']
    focal=cam['lens']*width/36
    for y in range(dx//2,height,dx):
        for x in range(dx//2,width,dx):
            ray=rotation@Vector((x+.5-width/2,height/2-y-.5,-focal))
            yield eye,ray.normalized()


def visible(scene,record,px=6):
    scene.frame_set(1)
    settings=json.loads(record.read_text('utf8'))['pairs']
    power=scene.objects[POWER]
    original=power.matrix_basis.copy()
    banks={}
    graph=bpy.context.evaluated_depsgraph_get()
    for side in 'LR':
        obj=scene.objects[BANK+side].evaluated_get(graph)
        data=obj.data
        # Only the skirt changes on the right. Exclude this support from
        # the target mask while retaining it as a potential obstruction.
        skip=range(1146,1172) if side=='R' else ()
        banks[side]=BVHTree.FromPolygons(
                [obj.matrix_world@v.co for v in data.vertices],
                [tuple(t.vertices) for t in data.loop_triangles
                 if t.polygon_index not in skip],all_triangles=True)
    output={}
    try:
        for name in SIDE+FITTED:
            cam=settings[name+'.day']['settings']
            scene.frame_set(cam['frame'])
            power.matrix_world=Matrix(cam['grip'])
            bpy.context.view_layer.update()
            graph=bpy.context.evaluated_depsgraph_get()
            counts={side:Counter() for side in banks}
            for eye,direction in grid(cam,px):
                for side,bvh in banks.items():
                    point,_,_,dist=bvh.ray_cast(eye,direction,.97)
                    if point is None:
                        continue
                    hit,_,_,face,who,_=scene.ray_cast(graph,eye,direction,distance=dist+.002)
                    if not hit:
                        raise ValueError((side,name,'bank unavailable'))
                    if side!='R' or who.name!=BANK+'R':
                        face=-1
                    counts[side]['skirt' if 1146<=face<1172 else who.name]+=1
            output[name]={key:dict(total=sum(row.values()),seen=row[BANK+key],
                   first=dict(sorted(row.items()))) for key,row in counts.items()}
    finally:
        scene.frame_set(1)
        power.matrix_basis=original
        bpy.context.view_layer.update()
    return dict(source=sha256(record.read_bytes()).hexdigest(),sample_spacing=px,counts=output)


def compare(before,after):
    """Unchanged projection of the bank itself, with increased sampled exposure."""
    if any(before[k]!=after[k] for k in ('source','sample_spacing')):
        raise ValueError('different sightline sampling')
    for key in SIDE+FITTED:
        previous=before['counts'][key]
        current=after['counts'][key]
        for side in 'LR':
            a,b=previous[side],current[side]
            if a['total']!=b['total'] or b['seen']<a['seen']:
                raise ValueError((key,side,a,b))
            if key in ('portIdle','portFull','starboardBank','seatGuide') and a['total'] and b['seen']==a['seen']:
                raise ValueError(('no additional exposure',key,side))
