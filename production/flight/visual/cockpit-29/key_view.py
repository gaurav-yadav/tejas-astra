"""Projected samples on unchanged left key faces and the narrow DISPLAY title band.

The camera and throttle matrices come from V87 and the original V86 left track capture.
These probes identify potential blockers. Inspect the images for readability.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

import bpy
from mathutils import Matrix,Vector
import numpy as np

SOURCE=Path(__file__).resolve().parents[3]/'evidence/cockpit-19/captures.json'
TRACK=SOURCE.parents[1]/'cockpit-17/captures.json'
DECK='SM_TJ_In_SidePanel_L'
POWER='SM_TJ_In_PowerGrip'
FACES={'DISPLAY':725,'L':815,'C':905,'R':995,'DAY':1085,'DIM':1175,'TEST':1265}
VIEWS=('mouldHi','mid','mould','runL','seatGuide','wallL','wallFull','postL','portIdle','portFull','left','lap','trackL')
FITTING=3856


def targets(shape):
    if len(shape.faces)!=4720 or shape.solids[82][2]!=FITTING:
        raise ValueError('Check C19 fitting indices')
    for title,index in FACES.items():
        tag=shape.patches[index][1]
        if not isinstance(tag,str) or tag.split(':')[-1]!=title:
            raise ValueError('Check C08 legend atlas')
        uv=shape.uvs[index]
        pts=np.array([shape.vertices[i] for i in shape.faces[index]])
        mat=np.column_stack((uv,np.ones(len(uv))))
        if not np.isfinite(mat).all() or not np.isfinite(pts).all():
            raise ValueError('Nonfinite key coordinates')
        fit,_,rank,_=np.linalg.lstsq(mat,pts,rcond=None)
        if rank!=3:
            raise ValueError('Degenerate key UVs')
        if np.max(np.abs(mat@fit-pts))>1.e-6:
            raise ValueError('Cap face is not planar in UV space')
        # Avoid the rolled border. Use the title strip at the top of the
        # group tile. This is a geometric mask, not a test of glyph strokes.
        if title=='DISPLAY':
            bounds=(.30,.70,.859,.967)
        else:
            bounds=(.06,.94,.075,.925)
        u0,u1,v0,v1=bounds
        for row,v in enumerate(np.linspace(v0,v1,7)):
            for col,u in enumerate(np.linspace(u0,u1,15)):
                yield (title,row,col),index,Vector((u,v,1.)@fit*.001)


def probe(scene,shape,views=VIEWS):
    pairs=json.loads(SOURCE.read_text(encoding='utf8'))['pairs']
    if 'trackL' in views:
        pairs['trackL.day']=json.loads(TRACK.read_text(encoding='utf8'))['pairs']['trackL.day']
    inputs={name:pairs[name+'.day']['settings'] for name in views}
    points=list(targets(shape))
    grip=scene.objects[POWER]
    frame=scene.frame_current
    basis=grip.matrix_basis.copy()
    result={}
    try:
        for name,cam in inputs.items():
            scene.frame_set(cam['frame'])
            grip.matrix_world=Matrix(cam['grip'])
            bpy.context.view_layer.update()
            graph=bpy.context.evaluated_depsgraph_get()
            root=scene.objects['TJ • Root'].matrix_world.copy()
            pose=Matrix(cam['pose'])
            eye=pose.translation
            local=pose.inverted()
            w,h=cam['size']
            focal=cam['lens']*w/36.
            mapping={}
            for label,index,pt in points:
                world=root@pt
                q=local@world
                if q.z>=0 or abs(focal*q.x/q.z)>=w/2 or abs(focal*q.y/q.z)>=h/2:
                    continue
                delta=world-eye
                ok,pos,_,face,obj,_=scene.ray_cast(graph,eye,delta.normalized(),distance=delta.length+.0004)
                if not ok:
                    raise ValueError(('Missed unchanged surface',name,label))
                if obj.name==DECK and face==index:
                    if (world-pos).length>.00001:
                        raise ValueError(('Wrong surface',name,label))
                    tag='face'
                elif obj.name==DECK and face>=FITTING:
                    tag='upright'
                else:
                    tag=obj.name
                mapping[label]=tag
            result[name]=mapping
    finally:
        scene.frame_set(frame)
        grip.matrix_basis=basis
        bpy.context.view_layer.update()
    return result


def compare(before,after):
    result={}
    for name in VIEWS:
        if name not in before or name not in after:
            raise ValueError(('Missing camera',name))
        old,new=before[name],after[name]
        if old.keys()!=new.keys() or not new:
            raise ValueError(('Unexpected probe mask',name))
        counts={}
        for title in FACES:
            area={key for key in old if key[0]==title}
            if not area:
                continue
            seen=[Counter(v[k] for k in area) for v in (old,new)]
            recovered=sum(old[k]=='upright' and new[k]=='face' for k in area)
            lost=sum(old[k]=='face' and new[k]!='face' for k in area)
            if lost or seen[1]['upright'] or seen[1]['face']!=seen[0]['face']+recovered:
                raise ValueError((name,title,'recheck sightline',seen,lost))
            counts[title]=dict(samples=len(area),before=seen[0]['face'],after=seen[1]['face'],
                               restored=recovered,obscured_by_upright=seen[1]['upright'])
        result[name]=counts
    for name,legends in (('mouldHi',('L','DAY')),('mid',('L','C')),('trackL',('L','DAY'))):
        if any(k not in result[name] or result[name][k]['restored']<1 for k in legends):
            raise ValueError(('Missing former obstruction',name))
    return dict(source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
                track_sha256=sha256(TRACK.read_bytes()).hexdigest(),grid=[15,7],views=result)
