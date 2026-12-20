"""Checks on the selected, reopened Blender art. In-memory challenges only.
Inspect both wing pairs, each panel on its own, the moving rudder and both
upper air brakes. Report surface crossings between unrelated groups.
"""
import bpy, math, json, hashlib, itertools, sys
from pathlib import Path
from mathutils.bvhtree import BVHTree

p=Path(bpy.data.filepath)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
stamp=json.loads((p.parent/'study.json').read_text())
assert bpy.app.background and digest(p)==stamp['sha256']
s=bpy.context.scene
root=s.objects['TJ • Root']
layer=bpy.context.view_layer
pair=layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert s.frame_current==1 and pair.exclude
pair.exclude=False
layer.update()
parts=[a+'Edge_'+b for a in ('Inner','Outer')for b in 'LR']+['FinRear']
get=lambda name:s.objects['SM_TJ_'+name]
controls=[s.objects['CTRL_TJ_'+name]for name in parts]
groups={k:sorted(o.name[6:] for o in c.children_recursive if o.type in ('MESH','CURVE'))for k,c in zip(parts,controls)}
brakes={'Brake_'+side:[stem+'_'+side for stem in ('AirBrake','AirBrakeReturn','AirBrakeDiagonal')]for side in 'LR'}
fixed=['Body','Fin','FinBase','FinInnerEdge','FinFrontReturn','FinSillReturn']
for side in 'LR':
    fixed.extend(stem+'_'+side for stem in ('Wing','AftStrip','AftStripEdge','AirBrakeLining','TankShell','TankBlend','TankGraphic'))
def mesh(k):
    deps=bpy.context.evaluated_depsgraph_get()
    o=get(k).evaluated_get(deps)
    geo=o.to_mesh()
    geo.calc_loop_triangles()
    xf=root.matrix_world.inverted()@o.matrix_world
    points=[xf@v.co for v in geo.vertices]
    faces=[tuple(t.vertices)for t in geo.loop_triangles]
    o.to_mesh_clear()
    assert len(faces)>0
    tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
    bounds=[(min(v),max(v))for v in zip(*points)]
    return bounds,tree,points
def local(o):
    mat=root.matrix_world.inverted()@o.matrix_world
    return tuple(x for row in mat for x in row)
s.frame_set(349)
stationary={k:local(get(k)) for k in fixed}
scene={k:mesh(k)for k in fixed}
neutral={k:mesh(k)for k in parts}
cache={}
collisions={}
stats={'ordered_pairs':0,'tri_tests':0,'largest_return_error':0.,'fixed_matrix_drift':0.}
poses={}
def test(label,when,brake,angles=None):
    s.frame_set(int(when),subframe=when%1)
    if angles is not None:
        for c,value in zip(controls,angles):c.rotation_euler.x=math.radians(value)
    if brake is not None:
        for side,value in zip('LR',brake):get('AirBrake_'+side).rotation_euler.x=math.radians(value)
    layer.update()
    actual=tuple(round(math.degrees(o.rotation_euler.x),5)for o in controls)
    actualbrake=tuple(round(math.degrees(get('AirBrake_'+side).rotation_euler.x),5)for side in 'LR')
    assert actualbrake==(brake or (0,0)),actualbrake
    if angles is not None:assert actual==tuple(angles)
    drift=max(abs(a-b)for k in fixed for a,b in zip(stationary[k],local(get(k))))
    assert drift<1.e-5
    stats['fixed_matrix_drift']=max(stats['fixed_matrix_drift'],drift)
    edge={k:mesh(k)for sub in groups.values()for k in sub}
    if actualbrake not in cache:
        cache[actualbrake]={k:mesh(k)for arr in brakes.values()for k in arr}
    surfaces={**scene,**edge,**cache[actualbrake]}
    for k,a in zip(parts,actual):
        if a==0:
            err=max((x-y).length for x,y in zip(edge[k][2],neutral[k][2]))
            assert err<.00001,(when,k,err)
            stats['largest_return_error']=max(stats['largest_return_error'],err)
    for i,k in enumerate(parts):
        for u in groups[k]:
            for v in fixed+sum([groups[h]for h in parts[i+1:]],[])+list(cache[actualbrake]):
                stats['ordered_pairs']+=1
                (a,t,_),(b,w,_)=surfaces[u],surfaces[v]
                if any(lo>high or low>hi for (lo,hi),(low,high)in zip(a,b)):continue
                stats['tri_tests']+=1
                hits=t.overlap(w)
                if hits:
                    collisions.setdefault(u+' × '+v,[]).append([label,len(hits)])
    poses[label]=dict(when=when,visual_angles=actual,temporary_brakes=actualbrake)
for q in range(349*4,445*4+1):
    test(str(q/4),q/4,None)
for q in range(349*2,445*2+1):
    test('open-'+str(q/2),q/2,(50,50))
for i,k in enumerate(parts):
    for sign,frame in (('a',373),('b',421)):
        first=[0]*len(controls)
        first[i]=poses[str(frame*1.)]['visual_angles'][i]
        test(k+'-'+sign,397,(50,0)if sign=='a'else(0,50),first)
for i,combo in enumerate(itertools.product(*[set((u,v))for u,v in zip(poses['373.0']['visual_angles'],poses['421.0']['visual_angles'])])):
    test('ends-'+str(i),397,(50,50),combo)
print('Surface check',len(poses),stats,[(k,len(v),v[:1])for k,v in collisions.items()])
assert not collisions
record=dict(sha256=stamp['sha256'],source=digest(Path(__file__)),parts=parts,groups=groups,brakes=brakes,
  fixed=fixed,tanks=True,scope='Root-relative evaluated mesh intersections of the five trailing groups with one another, both air-brake groups and the listed fixed meshes. Excludes intra-group joins and unrelated pairs. Integer and quarter-frame sweep, half-frame with temporary open brakes, ten isolated tests with split brakes, and 32 combinations of deflection endpoints. No continuous or physical clearance claim. Angles describe the local X visual controls only.',counts=stats,poses=len(poses),crossings=collisions,
  selected={k:v for k,v in poses.items()if k in ['349.0','373.0','397.0','421.0','445.0']or not k.startswith('open-') and k[0].isalpha()})
assert digest(p)==record['sha256'] and len(poses)==620
(p.parent/'wing-check.json').write_text(json.dumps(record,indent=1)+'\n')
