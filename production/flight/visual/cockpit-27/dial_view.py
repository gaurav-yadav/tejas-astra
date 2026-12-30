"""Compare first hits on unchanged right-hand controls, apart from the tray edge."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

# The V89 console kept all earlier faces in place. Indices here refer to
# the 125 solid components, not triangles. The tray and its trim are occluders.
BANK='SM_TJ_In_AftBank_R'
SOFT=('SM_TJ_Bolster_R','SM_TJ_In_SideHem_R')
VIEWS=('lap','right','starboardBank','seatGuide')
BANDS={'switches':(54,93),'plates':(96,97),'main':(98,100),
       'inner':(101,103),'outer':(104,106),'side':(115,116)}
SOURCE=Path(__file__).resolve().parents[3]/'evidence/cockpit-17/captures.json'


def targets(scene,shape):
    graph=bpy.context.evaluated_depsgraph_get()
    obj=scene.objects[BANK].evaluated_get(graph)
    data=obj.data
    if len(shape.solids)!=125 or len(data.polygons)!=len(shape.faces):
        raise ValueError('Check V89 bank groups')
    fields={}
    for key,(start,last) in BANDS.items():
        for i in range(start,last+1):
            _,_,j,count=shape.solids[i]
            for k in range(j,j+count):
                fields[k]=key
    points=[obj.matrix_world@v.co for v in data.vertices]
    triangles=[(tuple(t.vertices),fields[t.polygon_index]) for t in data.loop_triangles
               if t.polygon_index in fields]
    faces,kinds=zip(*triangles)
    tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
    corners=[points[i] for i in sorted({i for face in faces for i in face})]
    return tree,corners,kinds,fields


def directions(cam,step,index,tree,corners,kinds):
    pose=Matrix(cam['pose'])
    eye=pose.translation
    inverse=pose.inverted()
    rot=pose.to_3x3()
    w,h=cam['size']
    f=cam['lens']*w/36.
    pts=[inverse@p for p in corners]
    if max(p.z for p in pts)>=0:
        raise ValueError('Target behind camera')
    def samples(values,extent):
        lo=max(0,int(min(values))-1)
        hi=min(extent,int(max(values))+2)
        return range(lo+((index-lo)%step),hi,step)
    xs=samples([w/2.-f*p.x/p.z for p in pts],w)
    ys=samples([h/2.+f*p.y/p.z for p in pts],h)
    for y in ys:
        for x in xs:
            direction=(rot@Vector((x+.5-w/2,h/2-y-.5,-f))).normalized()
            p,_,j,distance=tree.ray_cast(eye,direction,.97)
            if p is not None:
                yield (x,y,kinds[j]),eye,direction,distance


def observe(scene,shape,step=2,views=VIEWS):
    scene.frame_set(1)
    inputs=json.loads(SOURCE.read_text(encoding='utf8'))['pairs']
    observations={}
    for view in views:
        settings=inputs[view+'.day']['settings']
        scene.frame_set(settings['frame'])
        tree,corners,kinds,fields=targets(scene,shape)
        graph=bpy.context.evaluated_depsgraph_get()
        offsets={}
        for index in (0,1):
            marks={}
            for tag,eye,direction,distance in directions(settings,step,index,tree,corners,kinds):
                ok,_,_,face,obj,_=scene.ray_cast(graph,eye,direction,distance=distance+.002)
                if not ok:
                    raise ValueError('Missed right controls')
                if obj.name==BANK:
                    hit=fields.get(face,'tray')
                elif obj.name in SOFT:
                    hit='padding'
                else:
                    hit=obj.name
                marks[tag]=hit
            offsets[str(index)]=marks
        observations[view]=offsets
        print('Dial view',view,[sum(k[2]==v for k,v in hits.items()) for hits in offsets.values()],flush=True)
    scene.frame_set(1)
    return observations


def compare(before,after,step=2,views=VIEWS):
    result={}
    for name in views:
        result[name]={}
        for shift in ('0','1'):
            a,b=before[name][shift],after[name][shift]
            if a.keys()!=b.keys():
                raise ValueError('Projected control mask changed')
            old=Counter(k[2] for k,v in a.items() if k[2]==v)
            new=Counter(k[2] for k,v in b.items() if k[2]==v)
            gains=Counter(k[2] for k,v in b.items() if k[2]==v and a[k]=='padding')
            losses=Counter(k[2] for k,v in a.items() if k[2]==v and b[k]!=v)
            if losses or any((new-old)[k]!=gains[k] for k in BANDS):
                raise ValueError((name,shift,'visibility regressions',losses,new-old,gains))
            if not gains['main'] or not old['switches']:
                raise ValueError((name,shift,'look again',old,gains))
            result[name][shift]=dict(targets=len(a),mask=sha256(json.dumps(sorted(a)).encode()).hexdigest(),
                                     prior=dict(old),now=dict(new),revealed=dict(gains))
    return dict(poses_sha256=sha256(SOURCE.read_bytes()).hexdigest(),pitch_px=step,offsets_px=[0,1],views=result)
