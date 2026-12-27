"""How much of each display does the animated artwork grip hide?

Run on a verified preview copy in Blender background mode. This comparison
uses a virtual camera and the visible grip meshes only. It cannot establish
real pilot vision, optical readability or clearance.
"""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here),str(here.parent/'live3d')]
from rig import Rig, REST, V80
from receiver import Receiver
from viewport import Studio, EXTRA, SIDES

rig = Rig()
studio = Studio(rig, Receiver(rig,rig.path.parent),list)
n = 40
grid = {}
for side in SIDES:
    obj = bpy.data.objects['SM_TJ_In_Display_'+side]
    a,b,c,d = [obj.matrix_world @ v.co for v in obj.data.vertices]
    assert a.y>b.y and c.z>b.z and d.y>c.y
    grid[side] = [a+(b-a)*((x+.5)/n)+(d-a)*((y+.5)/n)
                  for y in range(n) for x in range(n)]


def grip():
    vertices,faces = [],[]
    for name,(obj,_) in studio.grips.items():
        if name == 'PowerGrip':
            continue
        head=len(vertices)
        vertices.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        faces.extend(tuple(head+j for j in p.vertices) for p in obj.data.polygons)
    return BVHTree.FromPolygons(vertices,faces)


def project(name,offset):
    origin,focus,lens=EXTRA[name]
    eye=Vector(origin)+Vector((0,0,offset))
    rotation=(Vector(focus)-Vector(origin)).to_track_quat('-Z','Y').inverted()
    def inside(point):
        v=rotation @ (point-eye)
        return v.z<0 and abs(v.x)*lens < -v.z*18 and abs(v.y)*lens < -v.z*18*9/16
    return eye,{k:[p for p in ps if inside(p)] for k,ps in grid.items()}


def count(tree,eye,points):
    occluded=0
    for point in points:
        delta=point-eye
        if tree.ray_cast(eye,delta.normalized(),delta.length)[0] is not None:
            occluded+=1
    return {'frame':len(points),'blockedByGrip':occluded,'visible':len(points)-occluded}


def survey():
    views={'%s %+.3f'%(name,z):project(name,z)
           for name in ('Pilot','Panel') for z in (-.035,0,.035)}
    rows={k:[] for k in views}
    steps=[i/4 for i in range(-4,5)]
    for pitch in steps:
        for roll in steps:
            rig.state={**REST,'pitch':pitch,'roll':roll}
            studio.animate()
            bpy.context.view_layer.update()
            tree=grip()
            for key,(eye,panels) in views.items():
                cells={side:count(tree,eye,points) for side,points in panels.items()}
                rows[key].append(dict(pitch=pitch,roll=roll,**cells))
    output={}
    # Preserve the full grid for the offline inspection page. Each value
    # includes both camera clipping and obstruction by the grip.
    chart=dict(source=V80,rows=steps,columns=steps,points=n*n,
               cameras={k:[n*n-r['centre']['visible'] for r in samples] for k,samples in rows.items()})
    (rig.path.parent/'sightline-grid.json').write_text(json.dumps(chart,indent=2)+'\n')
    for key,data in rows.items():
        compact={}
        for side in SIDES:
            worst=min(data,key=lambda row:row[side]['visible'])
            compact[side]=dict(minimum=worst[side],neutral=data[40][side],
                               pose=[worst['pitch'],worst['roll']])
        output[key]=compact
        print(key,'neutral / lowest',[(side,compact[side]['neutral']['visible'],
                                      compact[side]['minimum']['visible']) for side in SIDES])
    return dict(source=V80,areaSamplesPerDisplay=n*n,posesPerView=len(steps)**2,
                aspect='16:9',measure='Samples inside the art camera minus grip occlusion only',
                offsets='Vertical scene offsets for sensitivity only',views=output)


if __name__=='__main__':
    output=survey()
    path=rig.path.parent/'sightlines.json'
    path.write_text(json.dumps(output,indent=2)+'\n')
