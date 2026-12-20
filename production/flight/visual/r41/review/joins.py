"""Read the saved intake study. Check local attachment on both sides.
The surfaces are an artist's representation with deliberate overlap,
not a physical assembly. Review the matching renders as well.
"""
from pathlib import Path
import json,hashlib,bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_text())
src=Path(bpy.data.filepath)
info=read(src.with_name('study.json'))
assert bpy.app.background and info['revision']=='mac-visual-r41'
assert info['sha256']==h(src)
assert info['direct_parent_sha256']==h(info['direct_parent'])
assert info['before']['actions']==info['after']['actions']
assert info['delta']['uvs']==dict(changed=[],new=[],removed=[])
assert info['delta']['curves']==dict(changed=['SM_TJ_ShoulderShade_'+k for k in 'LR'],new=[],removed=[])
s=bpy.context.scene
assert s.frame_current==1
root=s.objects['TJ • Root']
dg=bpy.context.evaluated_depsgraph_get()
def shape(key):
    ob=s.objects['SM_TJ_'+key]
    assert ob.parent==root and not ob.hide_render and not ob.hide_viewport
    o=ob.evaluated_get(dg)
    m=o.to_mesh()
    try:
        m.calc_loop_triangles()
        mat=root.matrix_world.inverted()@o.matrix_world
        vs=[mat@v.co for v in m.vertices]
        fs=[tuple(f.vertices)for f in m.loop_triangles]
        b=BVHTree.FromPolygons(vs,fs,all_triangles=True)
        return vs,fs,b
    finally:o.to_mesh_clear()
def check(name,parts):
    vs,fs,tree=parts
    area=min((vs[b]-vs[a]).cross(vs[c]-vs[a]).length*.5 for a,b,c in fs)
    assert area>1.e-10,(name,area)
    # Bevel caps on Blender curves have independent but exactly coincident
    # boundary vertices. Treat shared geometric vertices as neighbours.
    positions=[{tuple(vs[i])for i in tri} for tri in fs]
    overlaps=[(a,b)for a,b in tree.overlap(tree)if a<b and not positions[a].intersection(positions[b])]
    print(name,'tris',len(fs),'self crossings',len(overlaps),flush=True)
    assert not overlaps,(name,overlaps[:5])
    return dict(triangles=len(fs),min_triangle_area=area,nonadjacent_self_crossings=len(overlaps))
def contact(a,b):
    return len(a[2].overlap(b[2]))
body=shape('Body')
names=('ShoulderReturn','ShoulderShade','ShoulderWeb','DividerHeel','DividerMarks','Cheek','Lip','Mouth','Gap','InletBacking','CheekSeam','ShoulderTop')
data={}
report=dict(source=info['sha256'],script=h(__file__),parent=info['direct_parent_sha256'],
    frame=1,attachments={},mirror={},
    limit='Root space, evaluated render-visible meshes. Intentional intersections secure the static artwork. Tests cover edited surfaces and their immediate joins. Numerical checks do not judge silhouette or the identity and number of details on another aircraft.')
for side,sg in [('L',1),('R',-1)]:
    def get(stem):return shape(stem+'_'+side)
    q={n:get(n)for n in names}
    data[side]=q
    results={n:check(n+'_'+side,v)for n,v in q.items()}
    lip,cheek,mouth=map(get,('Lip','Cheek','Mouth'))
    a,d,w,u,marks=[q[n]for n in names[:5]]
    touch=dict(leading_web=contact(a,w),shade_web=contact(d,w),web_cheek=contact(w,cheek),
               web_lip=contact(w,lip),heel_cheek=contact(u,cheek),heel_body=contact(u,body))
    print(side,touch,flush=True)
    # A buried curve need not cut its host. Check every evaluated point
    # near the edited end in the local plate's transverse section.
    assert min(x for name,x in touch.items()if name!='shade_web')>0
    margins=[]
    for p in d[0]:
        if p.z>1.552:continue
        hits=[w[2].ray_cast((p.x,u*sg,p.z),(0,v*sg,0))[0]for u,v in ((0,1),(1.2,-1))]
        assert all(h is not None for h in hits)
        margins.append((sg*(p.y-hits[0].y),sg*(hits[1].y-p.y)))
    assert len(margins)>=32 and min(min(m)for m in margins)>0
    results['lower_shade']=dict(checked=len(margins),axis='local y',below_z=1.552,
        smallest_inner_gap=min(m[0]for m in margins),smallest_outer_gap=min(m[1]for m in margins))
    voids={key:contact(p,mouth)for key,p in q.items()if key!='Mouth'}
    assert not any(voids.values()),voids
    assert contact(lip,marks)==0
    wing=get('Wing')
    roots=dict(wing_web=contact(wing,w),wing_cheek=contact(wing,cheek),
        wing_top=contact(wing,q['ShoulderTop']),web_top=contact(w,q['ShoulderTop']),
        shadow_cheek=contact(q['Gap'],cheek),shadow_body=contact(q['Gap'],body),
        rim_seam=contact(q['CheekSeam'],cheek))
    assert min(roots.values())>0
    touch.update(roots)
    # The adjoining rings are deliberately coincident, including
    # the wall inside the lip. Check the authored points in root space.
    def control_points(n):
        ob=s.objects['SM_TJ_'+n+'_'+side]
        assert all((x-y).length<1.e-5 for x,y in zip(ob.matrix_world,root.matrix_world))
        return [v.co for v in ob.data.vertices]
    front=control_points('Cheek')
    rim=control_points('Lip')
    tunnel=control_points('Mouth')
    seam=s.objects['SM_TJ_CheekSeam_'+side].data.splines[0].points
    assert len(rim)==240 and len(tunnel)==120 and len(seam)==40
    errors={}
    for key,first,last in [('rim_to_skin',rim[:40],front[:40]),
                           ('rim_to_wall',rim[200:],tunnel[:40]),
                           ('seam_to_skin',[v.co.xyz for v in seam],front[40:80])]:
        err=max(min((p-v).length for v in last)for p in first)
        print(key,err)
        errors[key]=err
        assert err<.00001,(side,key,err)
    vs,fs,rails=marks
    assert len(vs)==4*32
    spans=[]
    for j in range(4):
        a0=32*j
        faces=[tri for tri in fs if a0<=min(tri)<a0+32]
        assert len(faces)==60 and all(max(tri)<a0+32 for tri in faces)
        item=BVHTree.FromPolygons(vs,faces,all_triangles=True)
        hits=dict(web=len(item.overlap(w[2])),body=len(item.overlap(body[2])))
        assert min(hits.values())>0,(j,hits)
        # Evaluate the actual thickened sheet on either side of each cap.
        # A point on the hidden end of a bar must lie between those skins.
        margins=[]
        for p in vs[a0:a0+8]:
            i=w[2].ray_cast((p.x,0,p.z),(0,sg,0))[0]
            o=w[2].ray_cast((p.x,sg*1.2,p.z),(0,-sg,0))[0]
            assert i and o
            margins.append(min((p.y-i.y)*sg,(o.y-p.y)*sg))
        print(side,j,hits,min(margins),flush=True)
        assert min(margins)>0.
        buried=[]
        for p in vs[a0+24:a0+32]:
            skin=body[2].ray_cast((p.x,sg*1.2,p.z),(0,-sg,0))[0]
            assert skin
            buried.append(sg*(skin.y-p.y))
        assert min(buried)>0.
        spans.append(dict(hits=hits,both_faces_margin=min(margins),body_margin=min(buried)))
    report['attachments'][side]=dict(parts=results,joins=touch,ring_mismatch=errors,mouth_intersections=voids,spans=spans)
for n in names:
    # Curves need not start their circular bevels at the same phase.
    # Compare control rails and evaluated sheet/mark vertex sets.
    def control(side):
        o=s.objects['SM_TJ_'+n+'_'+side]
        if o.type=='CURVE':
            return [p.co.xyz for p in o.data.splines[0].points]
        # The existing aft cutouts have different triangle layouts.
        # Compare the eight front rings including every newly lifted row.
        if n=='Cheek':return [p.co for p in o.data.vertices[:320]]
        return data[side][n][0]
    left,right=map(control,'LR')
    assert len(left)==len(right)
    e=max(min((p-V((q.x,-q.y,q.z))).length for q in right)for p in left)
    print(n,e,flush=True)
    assert e<.00008,(n,e)
    report['mirror'][n]=dict(points=len(left),max_nearest_delta=e)
assert info['sha256']==h(src)
if src.parent.name==info['revision']:
    dest=src.with_name('root-check.json')
    if dest.exists():assert read(dest)==report
    else:
        with dest.open('x')as f:json.dump(report,f,indent=1);f.write('\n')
print('Both dividers checked',src.name)
