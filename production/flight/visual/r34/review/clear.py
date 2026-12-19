"""Inspect the local model around the two new static forms.
Run on either direct parent 33 or its successor. Save records beside
the new study and compare against a temporary copy in project scratch.
"""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import sys,json,bpy,hashlib
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pass_art as art
src=Path(bpy.data.filepath)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
record=json.loads(src.with_name('study.json').read_text())
assert record['sha256']==sha(src)
s=bpy.context.scene
root=s.objects['TJ • Root']
de=bpy.context.evaluated_depsgraph_get()
work=Path('.research/mac-visual-r34')
bg=work/'retained-upper.json'
def protected():
    out={}
    # Check positions, winding, material names and all retained right UV
    # corners on the upper components, regardless of mesh index changes.
    for name in (art.L,art.R):
        ob=s.objects[name];me=ob.data
        xf=root.matrix_world.inverted()@ob.matrix_world
        pts=[art.local(xf@v.co)for v in me.vertices]
        data=[]
        for f in me.polygons:
            if min(pts[i][1]for i in f.vertices)<-60:continue
            q=[]
            for j,idx in zip(f.vertices,f.loop_indices):
                uv=tuple(me.uv_layers[0].data[idx].uv) if me.uv_layers else ()
                q.append(tuple(me.vertices[j].co)+uv)
            i=q.index(min(q));data.append((me.materials[f.material_index].name,q[i:]+q[:i]))
        out[name]=dict(faces=len(data),sha=hashlib.sha256(json.dumps(sorted(data)).encode()).hexdigest())
    return out
if record['sha256']==art.PARENT:
    bg.write_text(json.dumps(protected(),indent=1)+'\n')
    print('Parent',protected())
else:
    parent=json.loads(bg.read_text())
    assert parent==protected(),(parent,protected())
    assert record['direct_parent_sha256']==art.PARENT
    # Include the bevels. Clip the checks to the changed features only.
    def surface(ob,clip=None):
        e=ob.evaluated_get(de)
        xf=root.matrix_world.inverted()@e.matrix_world
        pts=[xf@v.co for v in e.data.vertices]
        ids=None if not clip else {i for i,p in enumerate(pts)if clip(*art.local(p))}
        faces=[tuple(p.vertices)for p in e.data.polygons if ids is None or set(p.vertices)<=ids]
        assert faces,ob.name
        if clip:assert len(faces)>10,ob.name
        return BVHTree.FromPolygons(pts,faces),[pts[j]for j in set(k for f in faces for k in f)],len(faces)
    rows={}
    for sign,side,name,tag in [(-1,'L',art.L,'left'),(1,'R',art.R,'right')]:
        new={'circular':surface(s.objects[name],lambda x,y,z:y<-62. and abs(x)>224.),
             'ledge':surface(s.objects[art.EDGE],lambda x,y,z:92.8<sign*x<209.2 and -111.<y<-97.7)}
        adjacent=['EndCaps_'+tag,'Keys_'+tag,'Frame_'+tag,'Display_'+tag,'Frame_centre',
                  'EndCaps_centre','WindowStrip_'+side,'SidePanel_'+side,'Sidebox_'+side]
        old={n:surface(s.objects['SM_TJ_In_'+n])for n in adjacent}
        for which,(tree,points,n)in new.items():
            comparisons={}
            for k,(other,verts,m)in old.items():
                a=len(tree.overlap(other))
                near=min(min(tree.find_nearest(v)[3]for v in verts),min(other.find_nearest(v)[3]for v in points))
                comparisons[k]=dict(overlap_pairs=a,sampled_distance=near)
            assert not tree.overlap(new['ledge'if which=='circular'else 'circular'][0])
            rows[side+' '+which]=dict(faces=n,adjacent=comparisons)
    hits=[(k,key,row)for k,d in rows.items()for key,row in d['adjacent'].items() if row['overlap_pairs']]
    print('Overlaps',hits)
    assert not hits
    assert bpy.data.materials[art.YELLOW].users==1
    summary=dict(source=sha(src),parent=art.PARENT,script=sha(Path(__file__)),retained_upper=parent,results=rows,
      limit='Model units. Static evaluated surfaces on the two lower display ledges and two outboard assemblies against named neighbours only. Intentional contact with the underlying fascia and within those assemblies excluded. Distances sample vertices, not a minimum wall thickness.')
    output=src.with_name('panel-check.json')
    output.write_text(json.dumps(summary,indent=1)+'\n')
    print('Compared',len(rows),'retained upper faces',parent)
