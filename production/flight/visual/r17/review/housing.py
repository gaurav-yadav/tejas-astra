"""Check the fixed deck artwork, UV retention and adjacent independent surfaces.
Small highlights, plug ends, backing, layered rib shells and shelf trim meet
within the same fixed artwork. No inference about physical construction.
"""
from pathlib import Path
import bpy,bmesh,hashlib,json
from mathutils.bvhtree import BVHTree
from itertools import product
p=Path(bpy.data.filepath)
s=bpy.context.scene
sha=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest()
read=lambda x:json.loads(Path(x).read_text())
stamp=read(p.with_name('study.json'))
assert bpy.app.background and stamp['sha256']==sha(p) and stamp['direct_parent_sha256']==sha(stamp['direct_parent'])
house=stamp['changes']['casing']
rails=stamp['changes']['shelf_curves']
others=stamp['changes']['finish']
root=s.objects['TJ • Root']
dg=bpy.context.evaluated_depsgraph_get()
lookup=lambda k:s.objects['SM_TJ_'+k]
sheet={}
overlay={}
report=dict(sha256=stamp['sha256'],test=sha(__file__),surfaces=sheet,detail_to_support=overlay,
        limit='Sampled visible surfaces on the static art. Internal trim, cable ends, rib layering and shelf contact are expected. UV coordinates on the changed earlier shapes are preserved. The separate housing art uses appearance shaders without a final texture layout.')
def inspect_mesh(name,m):
    b=bmesh.new()
    b.from_mesh(m)
    b.normal_update()
    q=dict(vertices=len(b.verts),faces=len(b.faces),
        volume=b.calc_volume(signed=True),reverse_or_open=sum(not e.is_contiguous or not e.is_manifold for e in b.edges),
        small=sum(f.calc_area()<1.e-12 for f in b.faces),uv=list(m.uv_layers.keys()))
    if name.split('/')[0] in rails:
        # Blender returns the cap and the barrel with duplicate boundary positions.
        # Inspect a disposable welded copy only. The study keeps the editable curves.
        bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=1.e-6)
        q['closed_after_merging_positions_at_1e_6']=all(e.is_manifold and e.is_contiguous for e in b.edges)
        q['unique_vertices']=len(b.verts)
        assert q['closed_after_merging_positions_at_1e_6']
    b.free()
    sheet[name]=q
    if (q['reverse_or_open'] and not q.get('closed_after_merging_positions_at_1e_6')) or q['small'] or q['volume']<=0:print('INSPECT',name,q)
def readshape(k):
    ob=lookup(k)
    ev=ob.evaluated_get(dg)
    m=ev.to_mesh();m.calc_loop_triangles()
    pts=[ev.matrix_world@v.co for v in m.vertices]
    tris=[tuple(t.vertices)for t in m.loop_triangles]
    if k in house+rails:
        assert ob.parent==root and not ob.animation_data
        if ob.type=='MESH':inspect_mesh(k+'/source',ob.data)
        inspect_mesh(k+'/evaluated',m)
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(pts,tris,all_triangles=True)
trees={k:readshape(k)for k in house+rails}
for k in house+rails:
    if k=='AftDeck':continue
    under='In_RearCover'if k=='In_RearTop'else 'In_RearInset_'+k[-1] if k.startswith('In_RearRuns')else 'In_RearFront'if k.startswith(('In_RearInset','In_RearCover'))else 'AftDeck'
    overlay[k]=[under,len(trees[k].overlap(trees[under]))]
assert min(n for under,n in overlay.values())>0,overlay
contacts=[]
independent=['HeadPad','Seat','Headrest','SeatRail_L','SeatRail_R','In_HeadCheek_L','In_HeadCheek_R','In_CrownLink','In_CrownUpright_L','In_CrownUpright_R','In_ShoulderRail_L','In_ShoulderRail_R']
for k in independent:
    tree=readshape(k)
    contacts+=[[k,other]for other,t in trees.items() if tree.overlap(t)]
report.update(unrelated=independent,contact=contacts,mat_users={m.name:m.users for m in bpy.data.materials if m.name.startswith('M_TJ_V17_')})
assert not contacts,contacts
for k,assign in others.items():
    assert all(b in [slot.material.name for slot in lookup(k).material_slots]for a,b in assign)
assert stamp['before']['uvs']==stamp['after']['uvs']
bad=[k for k,v in sheet.items()if k.split('/')[0]in house and (v['reverse_or_open']or v['small']or v['volume']<=0)]
print('HOUSING',len(sheet),'bad',bad,'other',contacts)
assert not bad and sha(p)==stamp['sha256']
p.with_name('housing-check.json').write_text(json.dumps(report,indent=1)+'\n')
