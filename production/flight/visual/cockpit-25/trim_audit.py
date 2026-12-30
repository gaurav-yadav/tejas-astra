"""Saved surface checks for the two pieces of canopy dressing on V90.

The moving geometry is rigid. Compare its own parts once in the closed pose,
then sample the fixed surroundings as the existing controller opens and closes.
"""
from collections import Counter,defaultdict
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from arch import PART,LINER,CANOPY,SLOT,require
from build_arch import points,signature


def bounds(pts):
    return pts.min(0),pts.max(0)


def near(a,b):
    return bool((a[0]<=b[1]).all() and (b[0]<=a[1]).all())


def surface(obj,local,graph):
    evaluated=obj.evaluated_get(graph)
    data=evaluated.to_mesh()
    try:
        matrix=local@evaluated.matrix_world
        data.calc_loop_triangles()
        xyz=np.asarray([matrix@pt.co for pt in data.vertices])*1000.
        faces=np.asarray([tuple(t.vertices) for t in data.loop_triangles],dtype=int)
        require(np.all(np.isfinite(xyz)),obj.name)
        return xyz,faces
    finally:
        evaluated.to_mesh_clear()


def islands(xyz,faces):
    # Bevel can reorder indices. Resolve connected faces before comparing
    # to the 39 old shells. Never assume that a new vertex comes last.
    adjacency=defaultdict(set)
    for a,b,c in faces:
        adjacency[a].update((b,c))
        adjacency[b].update((c,a))
        adjacency[c].update((a,b))
    left=set(adjacency)
    require(len(left)==len(xyz),'isolated vertices')
    while left:
        pending=[min(left)]
        ids=set()
        while pending:
            a=pending.pop()
            if a not in ids:
                ids.add(a)
                pending.extend(adjacency[a]-ids)
        left-=ids
        names=sorted(ids)
        lookup={v:i for i,v in enumerate(names)}
        tris=np.array([[lookup[v] for v in f] for f in faces if f[0] in ids])
        yield xyz[names],tris


def shape_key(piece):
    # Compare positions and oriented triangles up to cyclic face rotation.
    v,f=piece
    order=np.lexsort(v.T)
    index=np.argsort(order)
    rows=[]
    for face in index[f]:
        a,b,c=map(int,face)
        rows.append(min((a,b,c),(b,c,a),(c,a,b)))
    return tuple(map(tuple,v[order])),tuple(sorted(rows))


def tree(piece):
    return BVHTree.FromPolygons(*piece,all_triangles=True)


def topology(piece):
    xyz,faces=piece
    edges=Counter((a,b) for face in faces for a,b in zip(face,np.roll(face,-1)))
    require(all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()),'open or folded edge')
    a,b,c=(xyz[faces]-xyz.mean(axis=0)).transpose(1,0,2)
    require(np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-8),'collapsed face')
    require(np.einsum('ij,ij->',a,np.cross(b,c))>0,'inside-out shell')


def retain(scene):
    obj=scene.objects[PART]
    signature(obj)
    mesh=obj.data
    require((len(mesh.vertices),len(mesh.polygons))==(624,390),'V89 arch')
    verts=[v.co[:] for v in mesh.vertices]
    faces=[(p.vertices[:],p.material_index,p.use_smooth) for p in mesh.polygons]
    local=scene.objects['TJ • Root'].matrix_world.inverted()
    current=surface(obj,local,bpy.context.evaluated_depsgraph_get())
    original=Counter(shape_key(x) for x in islands(*current))
    return verts,faces,original


def separate(scene,shape,before):
    obj=scene.objects[PART]
    signature(obj)
    verts,faces,remains=before
    mesh=obj.data
    require(len(mesh.vertices)==len(verts)+len(shape.vertices) and
            len(mesh.polygons)==len(faces)+len(shape.faces),'saved counts')
    require([mesh.vertices[i].co[:] for i in range(len(verts))]==verts and
            [(p.vertices[:],p.material_index,p.use_smooth)
             for p in list(mesh.polygons)[:len(faces)]]==faces,'changed fastener source')
    local=scene.objects['TJ • Root'].matrix_world.inverted()
    m=local@obj.matrix_world
    xyz=np.asarray([m@v.co for v in list(mesh.vertices)[len(verts):]])*1.e3
    require(abs(xyz-np.asarray(shape.vertices)).max()<.001,'saved position')
    for i,face in enumerate(shape.faces):
        p=mesh.polygons[len(faces)+i]
        require(p.material_index==SLOT[shape.patches[i][0]] and p.use_smooth==shape.smooth[i]
                and list(p.vertices)==[j+len(verts) for j in face],'face '+str(i))
    remaining=remains.copy()
    seeds=[xyz[v:v+n].mean(0) for v,n,_,_ in shape.solids]
    old=[]
    added={}
    evaluated=surface(obj,local,bpy.context.evaluated_depsgraph_get())
    for piece in islands(*evaluated):
        key=shape_key(piece)
        if remaining[key]:
            old.append(piece)
            remaining[key]-=1
            continue
        topology(piece)
        dist=np.linalg.norm(seeds-piece[0].mean(0),axis=1)
        owner=int(dist.argmin())
        require(owner not in added and dist[owner]<4.,('unexpected shell',owner,dist[owner]))
        added[owner]=piece
    require(not +remaining and len(old)==39 and sum(len(v) for v,_ in old)==1872,
            'bevel shifted original fasteners')
    require(set(added)==set(range(len(seeds))),'unaccounted evaluated geometry')
    return old,added


def neighbors(scene,old,added):
    controller=scene.objects[CANOPY]
    group={o.name:o for o in controller.children_recursive if o.type in ('MESH','CURVE')}
    require(len(group)==23 and 'SM_TJ_V1_SillBreaks_R' in group,'incomplete canopy')
    graph=bpy.context.evaluated_depsgraph_get()
    local=scene.objects['TJ • Root'].matrix_world.inverted()
    union=bounds(np.concatenate([v for v,_ in added.values()]))
    other={o.name:surface(o,local,graph) for o in group.values() if o.name!=PART}
    other.update({f'fastener-{i:02d}':piece for i,piece in enumerate(old)})
    nearby={name:(bounds(v),tree((v,t))) for name,(v,t) in other.items() if near(bounds(v),union)}
    new={i:(bounds(v),tree((v,t))) for i,(v,t) in added.items()}
    pairs=[]
    roots=[]
    for i,(box,bvh) in sorted(new.items()):
        for name,(candidate,outer) in nearby.items():
            if near(box,candidate) and bvh.overlap(outer):
                require(name==LINER,('canopy contact',name,i))
                roots.append(i)
        for j,(second,inner) in new.items():
            if i<j and near(box,second) and bvh.overlap(inner):
                pairs.append((i,j))
    reached=set(roots)
    for _ in new:
        reached.update(a for a,b in pairs if b in reached)
        reached.update(b for a,b in pairs if a in reached)
    require(reached==set(new),('detached shell',set(new)-reached))
    return dict(canopy=sorted(group),direct=sorted(roots),links=sorted(pairs),
                retained_shells=len(old),retained_vertices=sum(len(x) for x,_ in old))

def travel(scene,added):
    """Sample the two sets of new bevelled faces only. All other canopy
    parts are rigid relative to them, including the nested right sill.
    """
    scene.frame_set(1)
    controller=scene.objects[CANOPY]
    root=scene.objects['TJ • Root']
    neighbors=sorted((o for o in controller.children_recursive if o.type in ('CURVE','MESH')),
                     key=lambda o:o.name)
    rest=controller.matrix_world.inverted()
    poses={o.name:np.array(rest@o.matrix_world) for o in neighbors}
    require(len(neighbors)==23 and all(not o.animation_data for o in neighbors),'unexpected parent')
    original=np.array(rest@root.matrix_world)
    moving=[]
    # Keep the edge and the lower bracket separate in the broad phase.
    for top in (False,True):
        count=0
        points=[]
        triangles=[]
        for v,t in added.values():
            if bool(v[:,2].mean()>2600.)!=top:
                continue
            points.append(v*.001)
            triangles.append(t+count)
            count+=len(v)
        moving.append((np.concatenate(points),np.concatenate(triangles).tolist()))
    fixed=[o for o in scene.objects if o.type in ('CURVE','MESH') and o.name not in poses and
           not o.hide_render and o.name.startswith(('SM_TJ_','H01'))]
    # Re-evaluate the fixed bounds at each sample. Only resolve the mesh
    # for an object whose box is crossed by one of the two additions.
    candidates=Counter()
    hits=[]
    largest=0.
    trace=[]
    for step in range(50,291):
        scene.frame_set(step//2,subframe=(step%2)*.5)
        graph=bpy.context.evaluated_depsgraph_get()
        current=controller.matrix_world.inverted()
        for o in neighbors:
            delta=np.abs(np.array(current@o.matrix_world)-poses[o.name])
            largest=max(largest,float(delta.max()))
        local=root.matrix_world.inverted()
        matrix=np.array(local@controller.matrix_world)@original
        trace.append(matrix)
        active=[]
        for pts,faces in moving:
            position=(pts@matrix[:3,:3].T+matrix[:3,3])*1000.
            active.append((bounds(position),position,faces))
        trees={}
        for original_obj in fixed:
            obj=original_obj.evaluated_get(graph)
            if obj.hide_render:
                continue
            transform=local@obj.matrix_world
            box=bounds(np.asarray([transform@Vector(v) for v in obj.bound_box])*1000.)
            search=[(i,p,t) for i,(bb,p,t) in enumerate(active) if near(bb,box)]
            if not search:
                continue
            v,f=surface(original_obj,local,graph)
            if not len(f):
                continue
            # A curve's object bounds can include unused space. Only
            # record a test when the tessellated surface is nearby.
            box=bounds(v)
            search=[(i,p,t) for i,p,t in search if near(active[i][0],box)]
            if not search:
                continue
            fixed_tree=tree((v,f))
            for index,xyz,tris in search:
                candidates[obj.name]+=1
                if index not in trees:
                    trees[index]=tree((xyz,tris))
                if fixed_tree.overlap(trees[index]):
                    hits.append((step/2,index,obj.name))
        if step%40==0:
            print('Trim travel',step/2,len(hits),flush=True)
    scene.frame_set(1)
    require(largest<3.e-6,('canopy child pose',largest))
    require(len(trace)==241 and max(abs(v-np.eye(4)).max() for v in (trace[0],trace[-1]))<2.e-6
            and abs(trace[96]-trace[144]).max()<2.e-6 and
            abs(trace[96]-np.eye(4)).max()>.5,'opening, hold, or closing pose drift')
    require(candidates and candidates.get("SM_TJ_Body",0)>0,"empty canopy neighborhood")
    require(not hits,('fixed contacts',len(hits),hits[:6]))
    return dict(first=25,last=145,step=.5,samples=len(trace),fixed=len(fixed),
                maximum_relative_matrix_delta=round(largest,9),tested=dict(sorted(candidates.items())),
                rigid=len(poses),overlaps=0)
