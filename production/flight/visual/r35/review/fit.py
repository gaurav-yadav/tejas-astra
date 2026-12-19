"""Collect the actual rendered-face positions and inspect the changed
keys and window strips in the two saved copies. Positions, clearances and
spacings in this file refer only to the artwork at frame one.
"""
from pathlib import Path
import sys,json,bpy,hashlib
from collections import Counter
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pass_art as art
src=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=json.loads(src.with_name('study.json').read_text())
assert sha(src)==meta['sha256']
old=meta['sha256']==art.PARENT
assert old or meta['direct_parent_sha256']==art.PARENT
scene=bpy.context.scene
assert scene.frame_current==1 and bpy.app.background
dg=bpy.context.evaluated_depsgraph_get()
root=scene.objects['TJ • Root']
ref=root.matrix_world.inverted()
out=Path('.research/mac-visual-r35')
def tree(ob,take=None):
    e=ob.evaluated_get(dg)
    v=[ref@e.matrix_world@p.co for p in e.data.vertices]
    pick={i for i,p in enumerate(v)if take(*art.local(p))} if take else set(range(len(v)))
    f=[tuple(p.vertices)for p in e.data.polygons if set(p.vertices)<=pick]
    assert len(f)
    return BVHTree.FromPolygons(v,f),[v[j]for j in set(i for face in f for i in face)]
def marks(k,win,bezel,sg):
    m=k.data
    xf=ref@k.matrix_world
    def centre(ids):
        return list(sum((xf@m.vertices[j].co for j in ids),Vector())/len(ids))
    uv=m.uv_layers[art.BEZEL]
    rows={};boxes=[]
    for off,name,t in [(0,'lower',.0383),(632,'upper',.9737)]:
        q=[]
        for j,start in enumerate(art.SLOTS,-2):
            indices=set(range(start+off+16,start+off+32))
            pair=[p for p in m.polygons if p.material_index==1 and set(p.vertices)<=indices and len(p.vertices)==8]
            assert len(pair)==2
            face=max(pair,key=lambda f:art.local(xf@f.center)[2])
            q.append(centre(list(face.vertices)))
            if not old:
                coords=[uv.data[i].uv.copy()for i in face.loop_indices]
                assert abs(sum(v.x for v in coords)/8-(.5-j*.1427))<.0001
                assert abs(sum(v.y for v in coords)/8-t)<.0001
                assert min(min(v)for v in coords)>0 and max(max(v)for v in coords)<1
            xs=[art.local(xf@m.vertices[v].co)[0]for v in range(start+off,start+off+32)]
            boxes.append([min(xs),max(xs)])
        rows[name]=q
    xm=ref@win.matrix_world
    d=win.data
    def middle(poly):return list(xm@poly.center)
    outer=[middle(d.polygons[i])for i in (31,111)]
    divs=[p for p in d.polygons if set(p.vertices)<=set(range(352,360))]
    div=max(divs,key=lambda p:art.local(xm@p.center)[2])
    assert len(divs)==6
    rings=[p for p in m.polygons if p.material_index==3 and len(p.vertices)==14 and art.local(xf@p.center)[2]>29.]
    assert len(rings)==8
    groups=sorted(rings,key=lambda p:art.local(xf@p.center)[0])
    midlines=[sorted([centre(list(p.vertices))for p in col],key=lambda y:-y[-1])for col in [groups[:4],groups[4:]]]
    gap=min(boxes[i+1][0]-boxes[i][1]for i in [0,1,2,3,5,6,7,8])
    assert gap>6.
    f=bezel.data
    strip=f.uv_layers[art.BEZEL]
    mapping=[]
    for p in (31,51):
        pts=[(art.local(ref@bezel.matrix_world@f.vertices[i].co)[0],strip.data[j].uv.x)for i,j in zip(f.polygons[p].vertices,f.polygons[p].loop_indices)]
        pitch=(max(pts)[0]-min(pts)[0])*.14/(max(pts)[1]-min(pts)[1])
        assert abs(pitch-(.14*145 if old else art.STEP))<.01
        mapping.append(pitch)
    if not old:
        tex=k.material_slots[1].material
        assert tex.name==art.MATERIAL and tex.users==2
        image=next(n for n in tex.node_tree.nodes if n.type=='TEX_IMAGE')
        assert image.image.name=='TJ • Bezel borders' and image.inputs[0].links[0].from_node.uv_map==art.BEZEL
        assert sum(1 for p in d.polygons if p.material_index==4 and len(p.vertices)==8)==28
        assert div.material_index==4
    return dict(rows=rows,rings=midlines,windows=outer,divider=middle(div),minimum_horizontal_key_gap=gap*.001,
        printed_trace_step=[v*.001 for v in mapping])
answers={}
for sg,long,side in art.LATERAL:
    k,bezel,b=[scene.objects[z]for z in art.objs(sg,long,side)]
    groups=marks(k,b,bezel,sg)
    new={'window':tree(b),'rows':tree(k,lambda x,y,z:103.5<abs(x)<198.5 and (y<-86.3 or y>36.5))}
    others={j:tree(scene.objects['SM_TJ_In_'+j])for j in
        ('Shade','ShoulderKeys_'+side,'EndCaps_'+long,'Frame_centre','Display_'+long,'Standby_'+side,'LowerReturn','HousingSide_'+side)}
    check={}
    for n,(a,v) in new.items():
        found={}
        for m,(tree2,q)in others.items():
            hits=len(a.overlap(tree2))
            assert hits==0,(n,m,hits)
            near=min(min(a.find_nearest(i)[3] for i in q),min(tree2.find_nearest(i)[3]for i in v))
            found[m]=dict(contacts=hits,sampled_distance=near)
        check[n]=found
    assert not new['window'][0].overlap(new['rows'][0])
    assert not new['window'][0].overlap(tree(bezel)[0])
    assert not new['window'][0].overlap(tree(k)[0])
    answers[side]=dict(landmarks=groups,adjacent=check)
    print(side,'separation',groups['minimum_horizontal_key_gap'],'window to hood',check['window']['Shade'])
data=dict(source=meta['sha256'],script=sha(Path(__file__)),sides=answers)
scratch=out/'parent.json'
if old:scratch.write_text(json.dumps(data,indent=1)+'\n')
else:
    prior=json.loads(scratch.read_text())
    assert prior['source']==art.PARENT and prior['script']==data['script']
    for side,row in answers.items():
        a=row['landmarks'];b=prior['sides'][side]['landmarks']
        assert a['rings']==b['rings']
        for key in a['rows']:
            assert (Vector(a['rows'][key][2])-Vector(b['rows'][key][2])).length<.000001
    data['parent']=prior
    data['limit']='Artwork at frame 1. Surface checks include bevels. Deliberate contact with the panel and with key bases is excluded. Distances sample vertices. Shape and shade require a visual comparison.'
    src.with_name('fit-check.json').write_text(json.dumps(data,indent=1)+'\n')
