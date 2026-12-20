"""Check the selected wing edges on both sides. First on 43 for the
unmodified points and rig, then on 44 for full sampled motion.
Blender in background. No writes to scene files.
"""
from pathlib import Path
import bpy,bmesh,json,hashlib,math
from mathutils.bvhtree import BVHTree as Tree
from mathutils import Vector as V
source=Path(bpy.data.filepath)
s=bpy.context.scene
root=s.objects['TJ • Root']
read=lambda p:json.loads(p.read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
record=read(source.with_name('study.json'))
old=record['revision']=='mac-visual-r43'
assert bpy.app.background and s.frame_current==1 and s['Mac study']==record['revision']
assert record['sha256']==sha(source)==read(source.with_name('reopen.json'))['sha256']
cache=Path('.research/mac-visual-r44/base-points.json')
def obj(name):return s.objects['SM_TJ_'+name]
def mat(o):return root.matrix_world.inverted()@o.matrix_world
def coords(pts):return [[round(x,7) for x in p] for p in pts]
def part(n):
    o=obj(n)
    dg=bpy.context.evaluated_depsgraph_get()
    ob=o.evaluated_get(dg)
    m=ob.to_mesh();m.calc_loop_triangles()
    points=[v.co.copy()for v in m.vertices]
    t=[tuple(f.vertices)for f in m.loop_triangles]
    bm=bmesh.new();bm.from_mesh(m)
    stats=dict(triangles=len(t),unpaired_edges=sum(not e.is_manifold for e in bm.edges),
         volume=bm.calc_volume(signed=True),min_face_area=min(f.calc_area()for f in bm.faces))
    bm.free()
    ob.to_mesh_clear()
    def update():
        xf=mat(o)
        pts=[xf@v for v in points]
        return Tree.FromPolygons(pts,t,all_triangles=True)
    tree=update()
    stats['separate_indices_overlaps']=sum(i<j and not set(t[i]).intersection(t[j])for i,j in tree.overlap(tree))
    if o.type=='MESH'or 'TipCap'in n:
        assert stats['min_face_area']>1.e-10 and stats['volume']>0 and stats['unpaired_edges']==0
        assert not stats['separate_indices_overlaps'],(n,stats)
    return tree,update,stats
def at(side):
    w=obj('Wing_'+side)
    o=obj('OuterEdge_'+side)
    rig=o.parent.parent
    return dict(wing=coords([p.co for p in w.data.vertices]),
        moving=coords([mat(o)@p.co for p in o.data.vertices]),
        at=coords([mat(rig).translation])[0],axis=coords([mat(rig).to_3x3().col[0]])[0])
base={k:at(k)for k in 'LR'}
if old:
    assert all(obj(n+'_'+q).parent.parent.name=='FRAME_TJ_'+n+'_'+q for n in ['OuterEdge']for q in 'LR')
    cache.write_text(json.dumps(dict(art=sha(source),code=sha(__file__),data=base)))
else:
    assert record['revision']=='mac-visual-r44'
    before=read(cache)
    assert before['art']==record['direct_parent_sha256']==sha(record['direct_parent'])
    assert before['code']==sha(__file__)
    assert all(record['after'][k]==record['before'][k]for k in ('actions','eyes','timeline','packed','lighting'))
    checks={}
    trees={}
    motions={}
    for k in 'LR':
        prior=before['data'][k];now=base[k]
        row={}
        for token,start,stop in [('wing',393,489),('moving',24,40)]:
            a,b=prior[token],now[token]
            assert len(a)==len(b)
            ds=[math.dist(i,j) for i,j in zip(a,b)]
            changes=[j for j,v in enumerate(ds)if v>3.e-6]
            assert changes and all(start<=i<stop for i in changes),changes
            ys=[max(abs(p[1])for p in points)for points in [a,b]]
            row[token]=dict(allowed_indices=[start,stop-1],changed_count=len(changes),
                maximum_unedited=max(ds[:start]+ds[stop:]),old_new_maximum_abs_y=ys)
        assert all(abs(val-4.10)<.000002 for val in row['wing']['old_new_maximum_abs_y'])
        row['rig']={id:dict(at=data['at'],axis=data['axis']) for id,data in [('old',prior),('new',now)]}
        get=lambda name:obj(name+'_'+k)
        cap=get('TipCap')
        ct=[mat(cap)@p.co.xyz for p in cap.data.splines[0].points]
        row['max_cap_point_distance']=max(math.dist(a,b)for a,b in zip(ct,now['wing'][472:489]))
        assert len(ct)==17 and row['max_cap_point_distance']<2.e-6
        rigid=get('OuterEdge')
        assert not rigid.data.shape_keys and not rigid.animation_data
        assert all(m.type in ('BEVEL','WEIGHTED_NORMAL')for m in rigid.modifiers)
        tr,update,health=part('OuterEdge_'+k)
        motions[k]=update
        row['topology']={'OuterEdge':health}
        fixed={};seat={}
        for name in ['Wing','TipCap','TipGlass','OuterEdgeReturn','LeadingJoint1','LeadingJoint15']:
            ob=get(name)
            assert ob.parent==root and not ob.animation_data
            fixed[name],_,row['topology'][name]=part(name+'_'+k)
            if name!='Wing':seat[name]=len(fixed['Wing'].overlap(fixed[name]))
        assert min(seat.values())>0
        row['fixed_contacts_with_wing']=seat
        row['samples']={}
        checks[k]=row
        trees[k]=fixed
    count=0
    for tick in range(349*4,445*4+1):
        f=tick/4
        s.frame_set(int(f),subframe=f%1.)
        for k in 'LR':
            moving=motions[k]()
            hits={n:len(moving.overlap(tree)) for n,tree in trees[k].items()}
            assert max(hits.values())==0,(k,f,hits)
            if f in (349,361,373,385,397,409,421,433,445):
                ob=obj('OuterEdge_'+k)
                checks[k]['samples'][int(f)]=dict(keyed_degrees=round(math.degrees(ob.parent.rotation_euler.x),5),
                    aft_corner=coords([mat(ob)@ob.data.vertices[37].co])[0])
        count+=1
    for k in 'LR':
        p=checks[k]['samples']
        for f in [397,445]:assert math.dist(p[349]['aft_corner'],p[f]['aft_corner'])<1.e-5
    check=dict(sha256=sha(source),previous=before['art'],script=sha(__file__),sides=checks,step=.25,
        first=349,last=445,samples_per_side=count,against_per_side=len(trees['R']),moving_hits=0,
        limits='Artwork units. Neutral source indices and point comparisons use a 0.000003 tolerance. Rigid evaluated meshes follow keyed transforms. Triangle overlaps are sampled, without a positive gap guarantee. Wing trim and lens seat intentionally inside the skin. Three open trim curves each side retain split end caps at evaluated vertices. Counts include touching triangle pairs on these caps. No global topology or mechanism claim.')
    with source.with_name('tip-check.json').open('x')as fp:
        json.dump(check,fp,indent=1);fp.write('\n')
    print(count,'times, both sides, no reported moving contacts')
assert sha(source)==record['sha256']
