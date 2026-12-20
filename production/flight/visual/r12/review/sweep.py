"""Test the keyed canopy and trim in a fresh, non-saving Blender process.
Both directions, original controller parents and the fully evaluated trim.
"""
from pathlib import Path
from math import degrees
import bpy
import bmesh
import json
import hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

s=bpy.context.scene
p=Path(bpy.data.filepath)
doc=json.loads(p.with_name('study.json').read_text())
sha=lambda q:hashlib.sha256(Path(q).read_bytes()).hexdigest()
assert bpy.app.background and s.frame_current==1 and sha(p)==doc['sha256']
assert sha(doc['direct_parent'])==doc['direct_parent_sha256']
ctrl=s.objects['CTRL_TJ_Canopy']
body=s.objects['TJ • Root']
kids=sorted(ctrl.children,key=lambda o:o.name)
dg=bpy.context.evaluated_depsgraph_get()
names=doc['changes']['child_poses_preserved']+list(doc['changes']['art'])
assert {o.name for o in kids}==set(names)
assert all(not o.animation_data and o.parent==ctrl for o in kids)
report=dict(sha256=sha(p),test=sha(__file__),moving=sorted(names),axis=list(ctrl.rotation_axis_angle[1:]),
            pivot=list(ctrl.location),surfaces={},checks=0,examples={},keyed=[],contacts=[],
            notes=('Evaluated mesh pairs sampled every half frame in both directions. The moving trim is a '
                   'single rigid group. Internal joins, such as the return to the existing rail, are intentional. '
                   'The test checks exterior intersections with fixed visible surfaces in the near envelope. '
                   'It does not establish real hinge construction or continuous clearance.'))


def union(pts):
    return pts.min(axis=0),pts.max(axis=0)


def touches(a,b):
    return (a[0]<=b[1]).all() and (a[1]>=b[0]).all()


def surface(o):
    e=o.evaluated_get(dg)
    m=e.to_mesh()
    m.calc_loop_triangles()
    faces=[t.vertices[:] for t in m.loop_triangles]
    xf=body.matrix_world.inverted()@e.matrix_world
    pts=np.array([xf@v.co for v in m.vertices])
    assert np.isfinite(pts).all()
    if o.name in doc['changes']['art']:
        for label,data in [('source',o.data),('evaluated',m)]:
            b=bmesh.new()
            b.from_mesh(data)
            open_edges=sum(not e.is_manifold or not e.is_contiguous for e in b.edges)
            bad=sum(f.calc_area()<1e-12 for f in b.faces)
            volume=b.calc_volume(signed=True)
            report['surfaces'][o.name+' / '+label]=dict(vertices=len(b.verts),faces=len(b.faces),
                 open_or_reversed=open_edges,degenerate=bad,signed_volume=volume)
            print('SURFACE',o.name,label,open_edges,bad,volume)
            b.free()
            assert open_edges==bad==0 and volume>0
    e.to_mesh_clear()
    return pts,faces


def tree(v,t):
    return BVHTree.FromPolygons(v,t,all_triangles=True)


def mat4(m):
    return np.array(m)


fixed={}
for o in bpy.context.view_layer.objects:
    if o in kids or o.type not in ('MESH','CURVE') or not o.name.startswith('SM_TJ_') or o.hide_render:continue
    xf=body.matrix_world.inverted()@o.matrix_world
    box=union(np.array([xf@Vector(v) for v in o.bound_box]))
    if not touches(box,([2.,-1.4,2.05],[3.68,.57,3.6])):continue
    pts,faces=surface(o)
    if faces:fixed[o.name]=(union(pts),tree(pts,faces))
report['fixed_surfaces']=sorted(fixed)
initial={}
for o in kids:
    pts,faces=surface(o)
    initial[o.name]=(pts,faces,mat4(ctrl.matrix_world.inverted()@o.matrix_world))
rest=ctrl.matrix_world.inverted()@body.matrix_world
active=tuple(doc['changes']['art'])
assert len(active)==3
seam={}
for side in 'LR':
    n='SM_TJ_CapRim_'+side
    r=tree(*initial[n][:2])
    # The new solids and the existing rail make one rigid moving assembly.
    for part in ['SM_TJ_CanopyRail_'+side,'SM_TJ_CanopyFlange_'+side]:
        pairs=r.overlap(tree(*initial[part][:2]))
        seam[part]=len(pairs)
    assert seam['SM_TJ_CanopyRail_'+side]
report['moving_trim_joint_pairs']=seam
max_delta=0
prev=0
frames=[1]+[k/2 for k in range(50,291)]+[193,241,337,565,601,673]
for frame in frames:
    s.frame_set(int(frame),subframe=frame%1)
    a=degrees(ctrl.rotation_axis_angle[0])
    xf=mat4(body.matrix_world.inverted()@ctrl.matrix_world@rest)
    assert -.0001<=a<=79.0001
    if frame<=25 or frame>=145:
        assert abs(a)<1e-4 and np.max(abs(xf-np.eye(4)))<.000002
    elif frame<73:assert a>prev
    elif frame<=97:assert abs(a-79)<.0001
    else:assert a<prev
    prev=a
    report['keyed'].append([frame,round(a,4)])
    for o in kids:
        points,faces,child=initial[o.name]
        rel=mat4(ctrl.matrix_world.inverted()@o.matrix_world)
        max_delta=max(max_delta,float(np.max(abs(rel-child))))
        pos=points@xf[:3,:3].T+xf[:3,3]
        area=union(pos)
        candidates=[(k,t) for k,(bb,t) in fixed.items() if touches(area,bb)]
        report['checks']+=len(candidates)
        if candidates:
            part=tree(pos,faces)
            for k,t in candidates:
                pairs=part.overlap(t)
                if pairs:report['contacts'].append([frame,o.name,k,len(pairs)])
    if frame in [1,25,35,48,62,73,97,103,109,115,121,129,137,145,673]:
        report['examples'][int(frame)]=dict(angle=round(a,4),transform=xf.round(7).tolist())
report['max_child_matrix_difference']=max_delta
report['samples']=len(frames)
s.frame_set(1)
print('CHECK',len(kids),len(fixed),len(frames),report['checks'],max_delta,len(report['contacts']),report['contacts'][:5])
assert not report['contacts'] and max_delta<2.e-6 and sha(p)==doc['sha256']
with p.with_name('canopy-check.json').open('x') as fp:
    json.dump(report,fp,indent=1)
    fp.write('\n')
