"""Which visible pieces account for the two thin slivers in flight study 36?
This probes the existing bank and tail views and the fixed contours of 36.
No camera or modelling writes to the saved file.
"""
from pathlib import Path
import sys,hashlib,json,bpy,math
from mathutils import Matrix,Vector as V
from mathutils.bvhtree import BVHTree
directory=Path(__file__).resolve().parent
sys.path.insert(0,str(directory))
from cameras import REVISION
src=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=Path('.research/mac-visual-r36')
shots=base/'shots'
s=bpy.context.scene
root=s.objects['TJ • Root']
assert bpy.app.background and sha(src)==REVISION and s.frame_current==1
def hit(folder,frame,xys):
    p=shots/folder
    data=json.loads(p.with_suffix('.json').read_text())
    assert data['source']==REVISION and data['frame']==frame and not data['tanks']
    assert data['projection']=='ORTHO'and data['image']==sha(p.with_suffix('.png'))
    assert data['capture']==sha(directory.parent/'capture.py')
    if folder.startswith('take'):
        assert data['wrapper']==sha(directory/'shoot.py') and data['script']==sha(directory/'cameras.py')
    else:assert data['optic']==sha(directory/'tips.py')
    s.frame_set(frame)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    world=root.matrix_world@Matrix(data['transform'])
    if 'world_camera'in data:
        exact=Matrix(data['world_camera'])
        assert max(abs(a-b)for q,r in zip(exact,world) for a,b in zip(q,r))<1.e-5
        world=exact
    ray=(-world.to_3x3().col[2]).normalized()
    w,h=data['size'];k=data['span']/w
    positions=[]
    for x,y,want in xys:
        v=world@V(((x+.5-w/2)*k,(h/2-y-.5)*k,-27))
        yes,point,normal,face,o,_=s.ray_cast(dg,v,ray,distance=18)
        name=o.name.removeprefix('SM_TJ_')if yes else None
        assert not yes or not o.hide_render
        assert name==want,(x,y,name,want)
        positions.append(dict(pixel=[x,y],first=name,face=face if yes else None,
            point=list(root.matrix_world.inverted()@point)if yes else None))
    return dict(frame=frame,input=folder,image=data['image'],size=data['size'],span=data['span'],
        aircraft=data['transform'],samples=positions)
wing=hit('take1/bank-0410',410,[(673,609,'OuterEdge_R'),(683,617,'TipCap_R'),
        (699,612,'TipCap_R'),(710,608,'Wing_R')])
tail=hit('fine36/tailR-0421',421,[(412,425,'FinRear'),(412,431,None),
        (412,436,'FinInnerEdge'),(412,439,'FinInnerEdge'),(412,442,'Fin'),(423,440,'Fin')])
def part(key):
    o=s.objects['SM_TJ_'+key]
    dg=bpy.context.evaluated_depsgraph_get()
    ob=o.evaluated_get(dg)
    m=ob.to_mesh();m.calc_loop_triangles()
    basis=root.matrix_world.inverted()@ob.matrix_world
    pts=[basis@p.co for p in m.vertices]
    tris=[tuple(t.vertices)for t in m.loop_triangles]
    tree=BVHTree.FromPolygons(pts,tris,all_triangles=True)
    ob.to_mesh_clear()
    return tree,pts
s.frame_set(349)
fixed=['Fin','FinBase','FinInnerEdge','FinFrontReturn','FinSillReturn',
       'Wing_L','Wing_R','TipCap_L','TipCap_R','TipGlass_L','TipGlass_R']
trees={k:part(k)for k in fixed}
joins={'fin':{},'wing':{}}
for k in fixed[:5]:
    for m in fixed[:fixed.index(k)]:joins['fin'][m+' / '+k]=len(trees[m][0].overlap(trees[k][0]))
for side in 'LR':
    rail=s.objects['SM_TJ_TipCap_'+side]
    basis=root.matrix_world.inverted()@rail.matrix_world
    w,points=trees['Wing_'+side]
    tip=[p for p in points if abs(p.y)>4.09995]
    sl=rail.data.splines[0]
    assert sl.use_cyclic_u and len(tip)==len(sl.points)==17
    errs=[min((p-basis@q.co.xyz).length for p in tip)for q in sl.points]
    hits=len(w.overlap(trees['TipCap_'+side][0]))
    assert hits and max(errs)<.000005
    joins['wing'][side]=dict(loop=len(tip),max_point_distance=max(errs),cap_wing_pairs=hits)
print(joins,flush=True)
poses={}
for f in (349,373,410,421,445):
    s.frame_set(f)
    pairs={}
    for k in ['OuterEdge_L','OuterEdge_R','FinRear']:
        active=part(k)[0]
        for name,(tree,points)in trees.items():
            if ('Fin'in k)==('Fin'in name):
                pairs[k+' / '+name]=len(active.overlap(tree))
    poses[f]=pairs
    print(f,[(k,v)for k,v in pairs.items()if v],flush=True)
notes=dict(source=REVISION,script=sha(Path(__file__)),wing=wing,tail=tail,joins=joins,poses=poses,
    limits='Centre rays sample the first surface in an 18-unit window starting at depth 27. A miss describes only that window. Static neighbours are evaluated at neutral. Testing the major moving faces at five poses does not certify continuous contact or exclude hidden overlap elsewhere. Counts are triangle pairs, not distances.')
assert sha(src)==REVISION
(base/'cut/turn/joins36.json').write_text(json.dumps(notes,indent=1)+'\n')
