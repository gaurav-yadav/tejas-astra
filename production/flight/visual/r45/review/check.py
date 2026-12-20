"""Inspect shroud contacts and changes in view of the glass and top row.
This measures the two edited objects in front of a chosen eye only.
It does not simulate projection, optics, head tracking or avionics.
Run on the saved 44 first, then 45, in a background Blender.
"""
from pathlib import Path
from mathutils.bvhtree import BVHTree as Tree
from mathutils import Vector as V
import bpy,hashlib,json,math,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import locate
src=Path(bpy.data.filepath)
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert bpy.app.background
data=load(src.with_name('study.json'))
s=bpy.context.scene
root=s.objects['TJ • Root']
assert data['revision'] in ('mac-visual-r44','mac-visual-r45')
assert sha(src)==data['sha256']==load(src.with_name('reopen.json'))['sha256']
assert s.frame_current==1
def object_for(k):return s.objects['SM_TJ_'+k]
def points(o):
    xf=root.matrix_world.inverted()@o.matrix_world
    return [xf@p.co for p in o.data.vertices]
def geom(k):
    deps=bpy.context.evaluated_depsgraph_get()
    ob=object_for(k).evaluated_get(deps)
    m=ob.to_mesh()
    try:
        m.calc_loop_triangles()
        xf=root.matrix_world.inverted()@ob.matrix_world
        v=[xf@p.co for p in m.vertices]
        faces=[tuple(p.vertices)for p in m.loop_triangles]
        return Tree.FromPolygons(v,faces,all_triangles=True),v
    finally:ob.to_mesh_clear()
lip='In_Lip';crest='In_Crest';glass='CabinGlassEdge'
targets=[lip,crest]
neighbours=[glass,'In_CombinerFoot','In_Brace_L','In_Brace_R','In_BraceFlanges_L',
  'In_BraceFlanges_R','In_KeypadHousing','In_KeypadButtons','In_KeyCollars','In_HousingSide_L',
  'In_HousingSide_R','In_Shade','In_Projector','In_Frame_centre','In_Fascia']
meshes={k:geom(k) for k in targets+neighbours}
contacts={}
for k in targets:
    tree,verts=meshes[k]
    contacts[k]={}
    for name,(other,_) in meshes.items():
        if k==name:continue
        contacts[k][name]=dict(pairs=len(tree.overlap(other)),
            nearest_sample=min(other.find_nearest(v)[3]for v in verts))
    row=contacts[k]
    assert row[crest if k==lip else lip]['pairs']>0
    assert all(not row[n]['pairs']for n in [glass,'In_KeypadButtons','In_KeyCollars'])
pane=points(object_for(glass))
assert len(pane)==6
keys=points(object_for('In_KeypadButtons'))
top=[]
for j in range(9):
    p=V(locate.position('0'+str(j)))
    assert min((p-q).length for q in keys)<.010
    top.append(p)
eyes={'centre':(0,0,0),'low':(0,0,-.052),'high':(0,0,.047),
    'left':(0,.067,.012),'right':(0,-.067,.012)}
samples={}
shape=[85,89]
for name,offset in eyes.items():
    eye=V((2.913,0,2.681))+V(offset)
    def hit(p):
        axis=p-eye
        for k in targets:
            if meshes[k][0].ray_cast(eye,axis.normalized(),axis.length)[0]is not None:return k
        return None
    result={'rows':[],'count':0,'eye':list(eye),'top_row':[hit(p)for p in top]}
    assert not any(result['top_row'])
    for iy in range(shape[1]):
        t=(iy+.5)/shape[1]
        # A conservative interior rectangle that omits the clipped corners.
        c=(pane[0]+pane[1]).lerp(pane[3]+pane[4],t)*.5
        a=[hit(c+V((0,.140*(.5-(ix+.5)/shape[0]),0))) for ix in range(shape[0])]
        result['rows'].append(''.join({None:'.',lip:'L',crest:'C'}[x] for x in a))
        result['count']+=sum(bool(x)for x in a)
    samples[name]=result
record=dict(source=sha(src),code=sha(Path(__file__)),locate=sha(here/'locate.py'),screen=[list(p)for p in pane],
  contacts=contacts,shape=shape,samples=samples)
prior=Path('.research/mac-visual-r45/old-glass.json')
print({k:q['count']for k,q in samples.items()},flush=True)
print({k:{n:c['pairs']for n,c in row.items()if c['pairs']}for k,row in contacts.items()},flush=True)
if data['revision'].endswith('44'):
    prior.write_text(json.dumps(record,indent=1)+'\n')
else:
    a=load(prior)
    assert a['source']==data['direct_parent_sha256']==sha(Path(data['direct_parent']))
    assert all(a[k]==record[k]for k in ('code','locate','shape','screen'))
    stats={}
    for key,res in samples.items():
        before=a['samples'][key]
        assert before['eye']==res['eye']
        added=[];gone=[]
        for j,(old,new)in enumerate(zip(before['rows'],res['rows'])):
            for i,(u,v)in enumerate(zip(old,new)):
                if u=='.'and v!='.':added.append((i,j))
                if u!='.'and v=='.':gone.append((i,j))
        stats[key]=dict(before=before['count'],after=res['count'],newly_hidden=len(added),
            revealed=len(gone),furthest_row=max((j for i,j in added),default=None))
    print(stats,flush=True)
    report=dict(sha256=data['sha256'],before=a,after=record,difference=stats,
      scope='Rays from five provisional eyes to an interior strip 0.140 model units across, 85 by 89 samples from bottom to top. L means a shroud hit, C a rounded crest hit after a clear shroud test. Other objects, glass effects and perspective area weighting excluded. A dot only means neither of these two objects intersected the ray. The top key tests use nominal face centres. Distances are one-way samples in artwork coordinates.')
    with src.with_name('shroud-check.json').open('x')as handle:
        json.dump(report,handle,indent=1);handle.write('\n')
assert sha(src)==data['sha256']
