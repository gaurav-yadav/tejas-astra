"""Separate overlaps between pieces of the lap tabs from internal foldovers."""
from pathlib import Path
import bpy,sys,json,hashlib,collections
from mathutils.bvhtree import BVHTree
from mathutils import Vector
root=Path.cwd()
p=Path(bpy.data.filepath)
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert bpy.app.background and out.is_relative_to(root) and not out.exists()
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha==json.loads((p.parent/'study.json').read_text())['sha256']
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
tests={}
for suffix in 'LR':
    n='SM_TJ_In_LapTab_'+suffix
    o=s.objects[n].evaluated_get(dg)
    m=o.to_mesh()
    m.calc_loop_triangles()
    verts=[v.co.copy()for v in m.vertices]
    pieces={}
    adj=collections.defaultdict(set)
    for e in m.edges:
        a,b=e.vertices[:]
        adj[a].add(b)
        adj[b].add(a)
    number=0
    for i in range(len(verts)):
        if i in pieces:continue
        fringe={i}
        while fringe:
            k=fringe.pop()
            pieces[k]=number
            fringe.update(j for j in adj[k] if j not in pieces)
        number+=1
    tris=[tuple(t.vertices) for t in m.loop_triangles]
    tree=BVHTree.FromPolygons(verts,tris,all_triangles=True)
    contact=collections.Counter()
    for a,b in tree.overlap(tree):
        if a>=b or set(tris[a])&set(tris[b]):continue
        ka,kb=sorted([pieces[tris[a][0]],pieces[tris[b][0]]])
        contact[(ka,kb)]+=1
    tests[n]=dict(parts=number,vertices=len(verts),triangles=len(tris),
       same_piece=sum(v for (a,b),v in contact.items()if a==b),
       between_pieces=sum(v for (a,b),v in contact.items()if a!=b),
       pairs={'%d/%d'%k:v for k,v in contact.items()})
    o.to_mesh_clear()
    print(n,number,tests[n]['same_piece'],tests[n]['between_pieces'])
out.write_text(json.dumps(dict(file=p.name,sha256=sha,script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
  tests=tests,note='Evaluated triangles in actual local coordinate space. Non-adjacent triangle contacts are counted separately by connected shell. Overlap counts vary with bevels and tessellation.'),indent=2)+'\n')
