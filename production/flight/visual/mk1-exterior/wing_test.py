"""Expanded from r16 for the V7 reopened copy. In-memory challenges only.
Inspect both wing pairs, each panel on its own, the moving rudder and both
upper air brakes. Report surface crossings between unrelated groups.
"""
import bpy, math, json, hashlib, itertools, sys
from pathlib import Path
from mathutils.bvhtree import BVHTree

p=Path(bpy.data.filepath)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert p.parent.resolve()==Path.cwd()/'.research/mk1-exterior/models'
stamp=json.loads(p.with_suffix('.json').read_text())
out=p.parent.parent/'tests'/(p.stem+'-wing.json')
assert not out.exists() and not bpy.context.scene.is_embedded_data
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
brakes={'Brake_'+side:[stem+'_'+side for stem in ('AirBrake','AirBrakeReturn','AirBrakeDiagonal','V1_BrakeLine','V1_BrakeSide','V5_BrakePlate')]for side in 'LR'}
fixed=['Body','Fin','FinBase','FinInnerEdge','FinFrontReturn','FinSillReturn','V6_Scoop_Brow']
for side in 'LR':
    fixed.extend(stem+'_'+side for stem in ('Wing','AftStrip','AftStripEdge','AirBrakeLining','TankShell','TankBlend','TankGraphic',
            'V5_BrakeWell','V5_Recess','InnerEdgeReturn','OuterEdgeReturn','TipCap','TipGlass',
            'LeadingJoint1','LeadingJoint15','V1_SkinWing','V1_FloorGrille'))
    if 'SM_TJ_V8_CoverInner_'+side in s.objects:
        for group in ('Inner','Outer'):
            cover='V8_Cover'+group+'_'+side
            fixed.append(cover)
            assert get(cover).parent==get('Wing_'+side)
            end='V8_End'+group+'_'+side
            assert end in groups[group+'Edge_'+side]
            assert get(end).parent==get(group+'Edge_'+side)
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
seats={}
for k in fixed:
    if k.startswith('V8_Cover'):
        side=k[-1]
        for other in ('Wing_'+side,'TankBlend_'+side,'TankGraphic_'+side,'TankShell_'+side,'Body'):
            hits=len(scene[k][1].overlap(scene[other][1]))
            seats[k+' × '+other]=hits
            assert bool(hits)==other.startswith('Wing_'), (k,other,hits)
for group,names in groups.items():
    for k in names:
        if k.startswith('V8_End'):
            hits=len(mesh(k)[1].overlap(neutral[group][1]))
            seats[k+' × '+group]=hits
            assert hits,k
tank_seats={}
if get('TankShell_L').data.uv_layers.get('UV_V9Shell'):
    # The tank wall meets the wing at the top and the shell at its foot.
    # Its smaller lobes live entirely on the body of the painted wall.
    for suffix in 'LR':
        skin,wall,point,wing=[stem+'_'+suffix for stem in ('TankShell','TankBlend','TankGraphic','Wing')]
        for left,right,touch in [
                (wall,wing,True),(wall,skin,True),(point,skin,True),
                (point,wall,False),(point,wing,False),(skin,wing,False),
                (wall,'Body',False),(point,'Body',False),(skin,'Body',False)]:
            value=len(scene[left][1].overlap(scene[right][1]))
            assert bool(value)==touch,(left,right,value)
            tank_seats[left+' × '+right]=value
        q=get(wall).data
        assert q.users==2 and not get(wall).modifiers and len(q.vertices)==1120
        q.calc_loop_triangles()
        points=[v.co.copy()for v in q.vertices]
        def piece(lo,hi):
            triangles=[t.vertices[:]for t in q.loop_triangles if lo<=t.vertices[0]<hi]
            assert triangles and all(lo<=i<hi for t in triangles for i in t)
            return BVHTree.FromPolygons(points,triangles,all_triangles=True)
        body=piece(0,572)
        for lo,hi in [(572,754),(754,846),(846,1028),(1028,1120)]:
            hits=len(body.overlap(piece(lo,hi)))
            assert hits,(lo,hi)
            tank_seats[wall+' × '+str(lo)]=hits
cache={}
collisions={}
stats={'ordered_pairs':0,'tri_tests':0,'largest_return_error':0.,'fixed_matrix_drift':0.}
poses={}
end_gaps={k:dict(low=100.,high=-100.,sample=None,record={}) for k in 'LR'}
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
    # The upper quarter views can put the distant underside grille directly
    # behind a moving corner. Check the separate span ranges in root space.
    for side in 'LR':
        inner=surfaces['InnerEdge_'+side][0][1]
        grille=surfaces['V1_FloorGrille_'+side][0][1]
        gap=inner[0]-grille[1] if side=='L' else grille[0]-inner[1]
        g=end_gaps[side]
        if gap<g['low']:g['low']=gap;g['sample']=label
        g['high']=max(g['high'],gap)
        if label in ('349.0','373.0','421.0'):
            g['record'][label]=dict(panel=inner,grille=grille,separation=gap)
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
for when in range(445,348,-1):
    test('back-'+str(when),when,None)
for i,k in enumerate(parts):
    for sign,frame in (('a',373),('b',421)):
        first=[0]*len(controls)
        first[i]=poses[str(frame*1.)]['visual_angles'][i]
        test(k+'-'+sign,397,(50,0)if sign=='a'else(0,50),first)
for i,combo in enumerate(itertools.product(*[set((u,v))for u,v in zip(poses['373.0']['visual_angles'],poses['421.0']['visual_angles'])])):
    test('ends-'+str(i),397,(50,50),combo)
print('Surface check',len(poses),stats,[(k,len(v),v[:1])for k,v in collisions.items()])
record=dict(sha256=stamp['sha256'],source=digest(Path(__file__)),parts=parts,groups=groups,brakes=brakes,
  fixed=fixed,tanks=True,grille_span_gaps=end_gaps,cover_seats=seats,tank_seats=tank_seats,scope='Root-relative evaluated mesh intersections of the five trailing groups with one another, both air-brake groups and the listed fixed meshes. Excludes intra-group joins and unrelated pairs. Quarter-frame sweep forward and integer frames backward, half-frame with temporary open brakes, ten isolated tests with split brakes, and 32 combinations of deflection endpoints. No continuous or physical clearance claim. Angles describe the local X visual controls only.',counts=stats,poses=len(poses),crossings=collisions,
  selected={k:v for k,v in poses.items()if k in ['349.0','373.0','397.0','421.0','445.0']or not k.startswith(('open-','back-')) and k[0].isalpha()})
assert digest(p)==record['sha256'] and len(poses)==717
out.write_text(json.dumps(record,indent=1)+'\n')
assert not collisions, list(collisions)
assert min(x['low'] for x in end_gaps.values())>0.
