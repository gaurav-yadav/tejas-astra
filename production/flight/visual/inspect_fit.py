"""Read-only Mac shape checks in an offline Blender instance. Supply -- report.json.
Checks the existing visual poses and their art only. Image review is a separate test.
"""
import bpy,bmesh,hashlib,json,sys
from pathlib import Path
from math import degrees
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
root=Path.cwd()
file=Path(bpy.data.filepath)
report=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert report.is_relative_to(root) and not report.exists() and report.suffix=='.json'
r=json.loads((file.parent/'study.json').read_text())
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert bpy.app.background and digest(file)==r['sha256'] and digest(root/r['direct_parent'])==r['direct_parent_sha256']
s=bpy.context.scene
air=s.objects['TJ • Root']
eye=s.camera
assert eye.name=='Review • Eye' and s.frame_current==1 and s['Mac study']==r['revision']
result=dict(file=file.name,sha256=digest(file),direct_parent_sha256=r['direct_parent_sha256'],
            script=digest(Path(__file__)),assembly='Root axes and Blender units. Angles and contact tests are for the artist model only.')
layer=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert layer.exclude
layer.exclude=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
obj={o.name[6:]:o for o in s.objects if o.type in ('MESH','CURVE') and o.name.startswith('SM_TJ_') and not o.hide_render}
changed=[n[6:] for k in ['new','changed'] for n in r['delta']['shapes'][k]]
shapes={}
tests={}
groups={}
for k,o in obj.items():
    p=o.parent
    while p and p!=air and not p.name.startswith('CTRL_TJ_'):p=p.parent
    groups[k]=p.name[8:] if p!=air else '-'
    ev=o.evaluated_get(dg)
    m=ev.to_mesh()
    m.calc_loop_triangles()
    shapes[k]=([v.co.copy()for v in m.vertices],[tuple(f.vertices)for f in m.loop_triangles],[Vector(v)for v in ev.bound_box])
    if k in changed:
        bm=bmesh.new();bm.from_mesh(m)
        tests[k]=dict(triangles=len(m.loop_triangles),tiny=sum(t.area<1.e-12 for t in m.loop_triangles),
            loose=sum(not e.link_faces for e in bm.edges),open_edges=sum(not e.is_manifold for e in bm.edges),
            signed_volume=bm.calc_volume(signed=True))
        bm.free()
    ev.to_mesh_clear()
result['evaluated']={'objects':len(shapes),'triangles_with_tanks':sum(len(a[1]) for a in shapes.values()),
    'triangles_without_tanks':sum(len(a[1])for k,a in shapes.items()if not k.startswith('Tank')),'edited_meshes':tests}
print('ISSUES',[(n,t)for n,t in tests.items()if t['tiny']or t['loose']or t['open_edges'] or t['signed_volume']<=0],flush=True)
trans,boxes,trees={},{},{}
def pose(f,items):
    s.frame_set(int(f),subframe=f-int(f))
    inv=air.matrix_world.inverted()
    for n in items:
        m=inv@obj[n].matrix_world
        trans[n]=m
        boxes[n]=[(min(g),max(g)) for g in zip(*(m@p for p in shapes[n][2]))]
        trees.pop(n,None)
def surf(n):
    if n not in trees:
        trees[n]=BVHTree.FromPolygons([trans[n]@p for p in shapes[n][0]],shapes[n][1],all_triangles=True)
    return trees[n]
def hit(x,y):
    if any(a>d or c>b for (a,b),(c,d) in zip(boxes[x],boxes[y])):return False
    return bool(surf(x).overlap(surf(y)))
pose(1,obj)
sides='LR'
rim=['V02_MainOuterLip_'+k for k in sides]
rear=[k for k in obj if k.startswith('In_Rear')]
assert all(k in obj for k in rim)and rear
result['shoulders']={}
for side,sg in [('L',1),('R',-1)]:
    k='ShoulderRamp_'+side
    near=['Body','Cheek_'+side,'Wing_'+side,'Oval_'+side,'OvalRim_'+side]
    spacing=[]
    for p in shapes['Oval_'+side][0]:
        a=trans['Oval_'+side]@p
        pt,*_=surf('Body').ray_cast(Vector((a.x,2*sg,a.z)),Vector((0,-sg,0)))
        assert pt is not None
        spacing.append(sg*(a.y-pt.y))
    # Check the actual evaluated return at each edge against the supporting skin.
    margins=[]
    for idx,v in enumerate(obj[k].data.vertices):
        if idx%7 not in {0,6} and idx//7 not in {0,22}:continue
        pt=trans[k]@v.co
        a=Vector((pt.x,pt.y,3.8))
        zz=[surf(q).ray_cast(a,Vector((0,0,-1)))[0] for q in near[:3]]
        margins.append(pt.z-max(p.z for p in zz if p is not None))
    result['shoulders'][side]=dict(contacts=[n for n in near if hit(k,n)],body_separation=[min(spacing),max(spacing)],
        margin_above_support=[min(margins),max(margins)],samples_above_support=sum(x>0 for x in margins),
        boundary_samples=len(margins))
print('SHOULDERS',result['shoulders'],flush=True)
result['stationary_contacts']={n:[k for k in sorted(obj)if k!=n and hit(n,k)]for n in rear+rim}
result['wheels']={}
for frame in [1,145,157,169,181,193,205,217,241,565,589,601]:
    s.frame_set(frame)
    heights={n:min((o.matrix_world@p).z for p in shapes[n][0])for n,o in obj.items()if n.endswith('Tyre')}
    result['wheels'][frame]=heights
print('PARKED',result['wheels'][1],flush=True)
# Evaluate the curtain and all moving trim against the fixed new cover.
moving=[n for n,c in groups.items()if c=='Canopy']
def sweep(label,frames,items,pairs):
    crossings={}
    for f in frames:
        pose(f,items)
        for a,b in pairs:
            if hit(a,b):crossings.setdefault(a+' / '+b,[]).append(f)
    result[label]=dict(samples=len(frames),frames=frames,pairs=len(pairs),crossings=crossings)
    print(label,len(frames),len(pairs),'crossing pairs',[(k,len(v))for k,v in crossings.items()][:16],flush=True)
sweep('moving_canopy',[1,*range(25,74),*range(97,146)],moving,[(a,b) for a in moving for b in rear])
pose(1,moving)
# Only the intentionally buried backing is allowed against its own hub and tyre.
moving=[n for n,c in groups.items()if c!='-' and c!='Canopy']
pairs=[]
for a in rim:
    for k in obj:
        if a==k or k in ('Main_'+a[-1]+'Hub','Main_'+a[-1]+'Tyre'):continue
        # Ignore shapes which never come near either rear wheel.
        if groups[k]=='-' and (boxes[k][0][0]>.1 or boxes[k][0][1]<-3.7 or boxes[k][2][0]>2.7):continue
        pairs.append((a,k))
frames=[1,145,151,157,163,169,181,193,205,217,*[i*.5 for i in range(482,675)],*[i*.5 for i in range(938,1131)],589,601]
sweep('moving_rims',frames,moving,pairs)
layer.exclude=True
pose(1,obj)
# Restore the actual camera, then classify a coarse grid on the three displays.
dg=bpy.context.evaluated_depsgraph_get()
sys.path.insert(0,str(root/'production/flight/cockpit'))
import views
result['eye']=[list(eye.location),degrees(eye.data.angle_x)]
result['screens']={}
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
for label,y,z in [('forward',0,0),('left',.055,0),('right',-.055,0),('higher',0,.028),('lower',0,-.028)]:
    views.aim(eye,'forward')
    eye.location=Vector(views.EYE)+Vector((0,y,z))
    bpy.context.view_layer.update()
    cam=eye.matrix_world.translation
    result['screens'][label]={}
    for key in ('left','centre','right'):
        o=obj['In_Display_'+key]
        vs=[o.matrix_world@v.co for v in o.data.vertices]
        hits={}
        for i in range(21):
            for j in range(21):
                a,b=(i+.5)/21,(j+.5)/21
                target=vs[0].lerp(vs[1],a).lerp(vs[3].lerp(vs[2],a),b)
                uv=world_to_camera_view(s,eye,target)
                if not (0<=uv.x<=1 and 0<=uv.y<=1 and uv.z>0):k='outside'
                else:
                    ok,_,_,_,ob,_=s.ray_cast(dg,cam,(target-cam).normalized(),distance=2)
                    k=ob.name[6:]if ok else 'none'
                hits[k]=hits.get(k,0)+1
        result['screens'][label][key]=hits
# Retest the two specific r01 strip rays. Each camera centre is sampled exactly.
result['rear_rays']={}
s.render.resolution_x,s.render.resolution_y=1728,972
for side,x in [('L',716),('R',1011)]:
    views.aim(eye,'turn-'+side)
    for offset in (0,.055):
        eye.location=Vector(views.EYE)+Vector((0,offset if side=='L' else -offset,0))
        bpy.context.view_layer.update()
        m=eye.matrix_world.copy()
        hits=[]
        for xx in range(x-9,x+10):
            d=(m.to_3x3()@Vector(((xx+.5-864)/1728.*36/eye.data.lens,(486-495.5)/1728.*36/eye.data.lens,-1))).normalized()
            ok,pt,n,i,o,t=s.ray_cast(dg,m.translation+eye.data.clip_start*d,d,distance=900)
            hits.append(o.name if ok else '-')
        result['rear_rays'][side+str(offset)]=dict(pixel=[x,495],centre=hits[9],neighbours=hits)
print('REAR RAYS',[(k,v['centre'])for k,v in result['rear_rays'].items()],flush=True)
print('SCREEN',result['screens']['forward'],flush=True)
result['limits']='Evaluated triangle surface intersections and pixel rays at stated poses. Deliberate backing contacts are included in stationary_contacts. Only the two intended backing contacts per rim are excluded from its motion test. No proof of shape accuracy, containment, between-frame clearance or runtime visibility.'
assert digest(file)==result['sha256']
with report.open('x')as f:json.dump(result,f,ensure_ascii=False,indent=1);f.write('\n')
