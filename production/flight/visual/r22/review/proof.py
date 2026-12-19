"""Inspect the modified face against its original mesh in a disposable
process. Preserve the baked finish and other islands. Frame 1 only.
"""
from pathlib import Path
import sys,json,hashlib,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import thumb
source=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
scene=bpy.context.scene
study=read(source.with_name('study.json'))
parent=Path(study['direct_parent'])
assert sha(source)==study['sha256']and sha(parent)==study['direct_parent_sha256']
assert bpy.app.background and scene.frame_current==1
assert study['revision']=='mac-visual-r22'and read(parent.with_name('study.json'))['after']==study['before']
assert all(study['before'][k]==study['after'][k]for k in study['after']if k!='shapes')
obj=scene.objects[thumb.NAME]
mesh=obj.data
with bpy.data.libraries.load(str(parent),link=False)as (old,new):
    assert mesh.name in old.meshes
    new.meshes=[mesh.name]
baseline=new.meshes[0]
changed=set(range(16,300))
assert len(mesh.vertices)==len(baseline.vertices)==644
moved=[i for i,(v,w)in enumerate(zip(baseline.vertices,mesh.vertices))if (v.co-w.co).length>1.e-7]
assert set(moved)==changed
for v,w in zip(baseline.attributes['V06 Contact'].data,mesh.attributes['V06 Contact'].data):assert v.value==w.value
assert thumb.wear(obj)==study['changes']['vertex_finish']
def faces(m):
    return {(tuple(p.vertices),p.material_index,p.use_smooth)for p in m.polygons if not set(p.vertices)&changed}
assert faces(mesh)==faces(baseline)
def manifold(m):
    bm=bmesh.new()
    bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    area=min(f.calc_area()for f in bm.faces)
    assert area>1.e-11
    volume=bm.calc_volume(signed=True)
    assert volume>0
    info=dict(vertices=len(bm.verts),faces=len(bm.faces),min_area=area,volume=volume)
    bm.free()
    return info
def tree(m,mat,allowed=None):
    m.calc_loop_triangles()
    tr=[tuple(t.vertices) for t in m.loop_triangles if allowed is None or set(t.vertices)<=allowed]
    return BVHTree.FromPolygons([mat@v.co for v in m.vertices],tr,all_triangles=True)
dg=bpy.context.evaluated_depsgraph_get()
body=scene.objects['TJ • Root']
inv=body.matrix_world.inverted()
parts={}
for key,o in scene.objects.items():
    if not key.startswith('SM_TJ_In_') or o==obj or o.hide_render or o.type!='MESH':continue
    evaluated=o.evaluated_get(dg)
    m=evaluated.to_mesh()
    parts[key]=tree(m,inv@o.matrix_world)
    evaluated.to_mesh_clear()
def compare(m):
    location=inv@obj.matrix_world
    pad=tree(m,location,changed)
    ring=tree(m,location,set(range(16,184)))
    adj=tree(m,location,set(range(300,644)))
    base=tree(m,location,set(range(16)))
    ribs=tree(m,location,set(range(184,200)))
    hits={k:len(h)for k,t in parts.items()if (h:=pad.overlap(t))}
    return dict(other_meshes=hits,neighbour_contact=len(pad.overlap(adj)),
        on_backing=len(ring.overlap(base)),on_insert=len(ring.overlap(ribs)),mesh=manifold(m))
previous,current=map(compare,[baseline,mesh])
print('Before',previous)
print('After',current)
assert current['on_backing'] and current['on_insert']
assert not (set(current['other_meshes'])-set(previous['other_meshes']))
assert current['neighbour_contact']<=previous['neighbour_contact']
report=dict(source=study['sha256'],direct_parent=study['direct_parent_sha256'],check=sha(__file__),
    pad_finish=thumb.wear(obj),untouched_faces=len(faces(mesh)),moved=len(moved),tested=len(parts),
    earlier=previous,selected=current,limit='Original face triangles against their adjacent components and the evaluated neighbouring interior. The pad overlaps its common backing and centre insert deliberately. No assessment of handle operation or the hand position.')
assert sha(source)==study['sha256']
if source.parent.name==study['revision']:
    with source.with_name('grip-check.json').open('x')as fp:json.dump(report,fp,indent=1);fp.write('\n')
