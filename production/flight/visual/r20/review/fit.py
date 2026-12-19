"""Read the selected file, verify the two lip roots, light stand-off,
rounded fin cap, mobile clearance and the paint assignments on both sides."""
from pathlib import Path
import bpy,hashlib,json,math,bmesh
from mathutils.bvhtree import BVHTree
file=Path(bpy.data.filepath)
doc=json.loads(file.with_name('study.json').read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert bpy.app.background and doc['sha256']==sha(file)
s=bpy.context.scene
root=s.objects['TJ • Root']
assert s.frame_current==1
def geo(name):
    o=s.objects['SM_TJ_'+name]
    m=o.data
    xf=root.matrix_world.inverted()@o.matrix_world
    m.calc_loop_triangles()
    return [xf@v.co for v in m.vertices],BVHTree.FromPolygons([xf@v.co for v in m.vertices],[list(p.vertices)for p in m.loop_triangles],all_triangles=True)
pts,fixed=geo('Fin')
cap,rounded=geo('FinCap')
assert fixed.overlap(rounded)
assert len(cap)==84
m=s.objects['SM_TJ_FinCap'].data
m.calc_loop_triangles()
uv=m.uv_layers['UV_Base']
assert all(min(x.uv)>0 and max(x.uv)<1 for x in uv.data)
def signed(q):
    a,b,c=[uv.data[i].uv for i in q.loops]
    return abs((a-b).cross(a-c))*.5
assert min(signed(t)for t in m.loop_triangles)>1e-8
front=max(v.x for v in cap)
end=[p for p in cap if abs(p.x-front)<.00001]
# Check the flat end including its perimeter and interior samples.
from mathutils import Vector as V
clear=[]
middle=sum(end,V())/len(end)
for u,v in zip(end,end[1:]+end[:1]):
    for i in range(4):
        for j in range(5):
            p=middle.lerp(u.lerp(v,i/4.),j/4.)
            near=fixed.find_nearest(p)
            clear.append(near[3])
            assert fixed.ray_cast(p,(1.,0,0),2.)[0] is None,p
assert min(clear)>.001,min(clear)
result={}
for side,sg in [('L',1),('R',-1)]:
    verts,lip=geo('CapStrip_'+side)
    intersections=fixed.overlap(lip)
    strip,light=geo('FinStrip_'+side)
    gaps=[]
    for p in strip:
        q=fixed.ray_cast((p.x,sg*.4,p.z),(0,-sg,0),.4)[0]
        assert q is not None
        gaps.append((p.y-q.y)*sg)
    print(side,'lip root triangles',len(intersections),'light range',min(gaps),max(gaps))
    assert intersections and not rounded.overlap(lip)
    assert min(gaps)>0 and max(gaps)<.013
    result[side]=dict(lip_fixed_overlap_pairs=len(intersections),light_offset=[min(gaps),max(gaps)])
image=bpy.data.images[doc['changes']['fin']['paint']['plate']]
assert hashlib.sha256(image.packed_file.data).hexdigest()==doc['new_data_maps'][image.name]
for name in ('Fin','FinRear'):
    mat=s.objects['SM_TJ_'+name].material_slots[0].material
    assert any(n.image==image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
print('END',min(clear),'fin cap triangles',len(m.loop_triangles))
assert doc['sha256']==sha(file)
record=dict(sha256=sha(file),script=sha(Path(__file__)),image=image.name,side=result,
    cap_triangles=len(m.loop_triangles),min_end_gap=min(clear),end_samples=len(clear),
    note='The new fixed cap and each lip overlap the parent skin by design. Fin tips and body load are provisional. Stand-off and local front face checks measure only the artwork.')
with file.with_name('cap-check.json').open('x')as fp:json.dump(record,fp,indent=1);fp.write('\n')
