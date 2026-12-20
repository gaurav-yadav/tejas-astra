"""Check the actual centre return, editable frame and installed neighbours.
Run from the project root on the previous copy (baseline), then the new
copy. All quantities are visual-model checks in Blender's local space.
"""
import sys,json,bpy,hashlib
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pass_art as art
src=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
data=json.loads(src.with_name('study.json').read_text())
assert bpy.app.background and data['sha256']==sha(src)
s=bpy.context.scene
root=s.objects['TJ • Root']
mesh=s.objects[art.FRAME].data
de=bpy.context.evaluated_depsgraph_get()
prior=Path('.research/mac-visual-r42/frame-before.json')
geometry=dict(vertices=[list(t.co)for t in mesh.vertices],
   faces=[list(f.vertices)for f in mesh.polygons],
   normals=[list(c.vector)for c in mesh.corner_normals])
mats=[mesh.materials[t.material_index].name for t in mesh.polygons]
frame=dict(sha=hashlib.sha256(json.dumps(geometry).encode()).hexdigest(),materials=mats)
if data['sha256']==art.PARENT:
    prior.write_text(json.dumps(frame,indent=1)+'\n')
    print('Before',frame['sha'])
else:
    previous=json.loads(prior.read_text())
    assert previous['sha']==frame['sha'] and len(mats)==len(previous['materials'])
    changed=[i for i,v in enumerate(mats)if v!=previous['materials'][i]]
    assert changed==[6] and mats[6]=='M_TJ_V03_Edge',changed
    assert data['direct_parent_sha256']==art.PARENT
    assert set(data['delta']['shapes']['new'])=={art.NAME}
    ob=s.objects[art.NAME]
    assert ob.parent==root and not ob.animation_data and not ob.hide_render
    def shape(o):
        e=o.evaluated_get(de)
        f=root.matrix_world.inverted()@e.matrix_world
        m=e.to_mesh()
        try:
            v=[f@t.co for t in m.vertices]
            p=[tuple(t.vertices)for t in m.polygons]
            return BVHTree.FromPolygons(v,p)if p else None,v,p
        finally:e.to_mesh_clear()
    tree,v,faces=shape(ob)
    pieces=data['changes']['pieces']
    shapes={}
    end=0
    for i,part in enumerate(pieces):
        j=part['start']
        assert j==end
        end=j+part['count']
        d=BVHTree.FromPolygons(v,faces[j:end])
        overlaps=sorted([idx for idx,t in shapes.items()if d.overlap(t)])
        assert not i or overlaps,(i,part)
        part['attached_to']=overlaps
        shapes[i]=d
    assert end==len(faces)
    n=0
    contacts={}
    chosen=('Frame_centre','Display_centre','EndCaps_centre','Keys_centre','LowerBead','CombinerFoot','Fascia','GripCap')
    gap={}
    for other in s.objects:
        if other==ob or other.type not in ('MESH','CURVE') or other.hide_render or not other.name.startswith('SM_TJ_In_'):continue
        parts=shape(other)
        q=parts[0]
        if q is None:continue
        n+=1
        overlap=tree.overlap(q)
        if overlap:contacts[other.name]=len(overlap)
        if other.name[9:] in chosen:
            gap[other.name]=min(q.find_nearest(p)[3]for p in v)
    print('Studied',n,'contacts',contacts,'samples',gap,flush=True)
    assert set(contacts)=={'SM_TJ_In_Fascia',art.FRAME}
    assert len(gap)==len(chosen)
    # No separate decorative dot may intersect either supporting surface.
    for k in contacts:
        q=shape(s.objects[k])[0]
        assert all(not q.overlap(t)for i,t in shapes.items()if i)
    result=dict(source=sha(src),parent=art.PARENT,script=sha(Path(__file__)),frame_geometry_hash=frame['sha'],
      frame_material_change=dict(index=6,was=previous['materials'][6],now=mats[6]),new_object=ob.name,
      local_neighbours=n,overlap_pairs=contacts,vertex_distances=gap,
      pieces=pieces,limits='Frame 1. Tests the added static form against visible cockpit meshes and curves named SM_TJ_In_. The new piece intentionally beds into the fascia and frame. Distances sample vertices in the artwork. No physical clearance claim.')
    if src.parent.name=='mac-visual-r42':
        target=src.with_name('return-check.json')
        if target.exists():assert result==json.loads(target.read_text())
        else:target.write_text(json.dumps(result,indent=1)+'\n')
    print('Checked',len(shapes),'pieces')
