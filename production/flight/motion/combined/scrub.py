"""Scrub the selected scene forward and backward through every whole frame.
Run on the saved study in background Blender, once with -- clean and once
with -- pair. This checks repeatability, visible directions and attachments.
It neither plays a physics simulation nor derives a real tyre speed.
"""
import hashlib,json,sys,math
from pathlib import Path
import bpy
import numpy as np

source=Path(bpy.data.filepath)
out=Path('production/evidence/mac-combined-21')
setting,=sys.argv[sys.argv.index('--')+1:]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
version=json.loads(source.with_name('study.json').read_text())
assert sha(source)==version['sha256'] and version['revision']=='mac-visual-r21'
s=bpy.context.scene
assert bpy.app.background and s.frame_current==1 and setting in ('clean','pair')
layer=bpy.context.view_layer
extra=layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert extra.exclude and s.frame_end==673
if setting=='pair':
    extra.exclude=False
    layer.update()
graph=bpy.context.evaluated_depsgraph_get()
root=s.objects['TJ • Root']
objects=sorted([root]+[o for o in root.children_recursive if o.name in layer.objects],key=lambda o:o.name)
index={o.name:i for i,o in enumerate(objects)}
assert ('SM_TJ_TankShell_L'in index)==('SM_TJ_TankShell_R'in index)==(setting=='pair')
channels=[]
actions={}
for owner in list(s.objects)+list(bpy.data.materials)+list(bpy.data.lights)+list(bpy.data.worlds):
    for holder in (owner,getattr(owner,'node_tree',None)):
        if not holder:continue
        ad=holder.animation_data
        if not ad or not ad.action:continue
        assert not ad.drivers and not ad.nla_tracks
        action=ad.action
        curves=action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
        assert action.name not in actions
        actions[action.name]=dict(owner=owner.name,channels=len(curves),span=list(action.frame_range))
        for c in curves:
            channels.append((holder,c.data_path,c.array_index))
assert len(actions)==len(bpy.data.actions)==32
def properties():
    values=[]
    for holder,path,i in channels:
        val=holder.path_resolve(path)
        values.append(val if isinstance(val,(int,float))else val[i])
    return np.array(values)
def matrix_set():
    return np.array([[z for row in o.matrix_world for z in row]for o in objects],dtype=np.float64).reshape((-1,4,4))
def ctrl(name):return s.objects['CTRL_TJ_'+name]
rigid=[o for o in objects if o!=root and not (o.animation_data and o.animation_data.action)]
diagonals=[o for o in rigid if o.name.startswith('SM_TJ_AirBrakeDiagonal_')]
assert len(diagonals)==2 and all(len(o.constraints)==1 and o.constraints[0].type=='STRETCH_TO'for o in diagonals)
rigid=[o for o in rigid if o not in diagonals]
parents=np.array([index[o.parent.name]for o in rigid])
children=np.array([index[o.name]for o in rigid])
m=matrix_set()
attached=np.linalg.inv(m[parents])@m[children]
ir=index[root.name]
integer=range(1,s.frame_end+1)
poses=np.empty((s.frame_end,len(objects),4,4))
values=np.empty((s.frame_end,len(channels)))
root_matrices=np.empty((s.frame_end,4,4))
trace=np.empty((s.frame_end,6))
tires={}
for wheel in ('Main','Front'):
    for side in 'LR':
        key='SM_TJ_'+wheel+'_'+side+'Tyre'
        tyre=s.objects[key].evaluated_get(graph)
        vertices=np.array([tuple(v.co)for v in tyre.data.vertices])
        tires[wheel+side]=(index[key],np.c_[vertices,np.ones(len(vertices))])
shifts=[]
for f in integer:
    s.frame_set(f)
    world=matrix_set()
    poses[f-1]=world
    values[f-1]=properties()
    root_matrices[f-1]=world[ir]
    trace[f-1]=[ctrl('MainWheel_R').rotation_euler.y,ctrl('FrontWheel_L').rotation_euler.y,
        ctrl('FrontCarrier').rotation_euler.z,ctrl('Canopy').rotation_axis_angle[0],
        s.objects['SM_TJ_AirBrake_L'].rotation_euler.x,s.objects['SM_TJ_AirBrake_R'].rotation_euler.x]
    shifts.append(np.max(np.abs(world[parents]@attached-world[children])))
    if f%168==0:print(setting,'forward',f,flush=True)
assert np.isfinite(poses).all() and np.isfinite(values).all()
max_pose=max_channel=0.
bad=[]
for f in reversed(integer):
    s.frame_set(f)
    delta=np.max(np.abs(matrix_set()-poses[f-1]))
    diff=np.max(np.abs(properties()-values[f-1]))
    max_pose=max(max_pose,float(delta));max_channel=max(max_channel,float(diff))
    if delta>1e-5 or diff>1e-6:bad.append(f)
    if f%168==0:print(setting,'reverse',f,flush=True)
print('Scrub',max_pose,max_channel,len(bad),'attached',max(shifts),flush=True)
tip_error={}
for o in diagonals:
    j=index[o.name]
    tip=poses[:,j,:3,1]+poses[:,j,:3,3]
    target=poses[:,index[o.constraints[0].target.name],:3,3]
    anchor=np.linalg.inv(poses[:,index[o.parent.name]])@poses[:,j]
    tip_error[o.name]=dict(tip=float(np.linalg.norm(tip-target,axis=1).max()),
                            base=float(np.abs(anchor[:,:3,3]-anchor[0,:3,3]).max()))
    assert max(tip_error[o.name].values())<1.e-5
# The studio inspection holds the airplane still and moves a floor strip.
# Compare the displacement of the actual lowest tyre vertices, tracking
# their indices to the next frame. The floor in the proof uses this phase.
body=np.linalg.inv(root_matrices)[:,None,:,:]@poses
floor=-.347594*trace[:,0]
ticks=[i-1 for start,end in [(145,233),(577,657)]for i in range(start,end) if abs(floor[i]-floor[i-1])>1.e-6]
assert ticks and len(ticks)==np.count_nonzero(np.abs(np.diff(floor))>1.e-6)
spin={}
centres={}
samples=[1,25,49,73,97,121,145,157,169,181,193,205,217,233,241,265,289,306,313,337,
         349,373,397,421,445,469,493,500,517,541,565,577,589,601,625,641,657,673]
for k,(j,v)in tires.items():
    centres[k]=(body[:,j]@v.mean(0))[:,:3]
    along=[]
    for i in ticks:
        heights=v@poses[i,j,2]
        foot=v[heights<heights.min()+1.e-5].mean(0)
        dx=float((poses[i+1,j,0]-poses[i,j,0])@foot)
        dt=float(floor[i+1]-floor[i])
        along.append([i+1,dx,dt,dx/dt])
    wrong=[int(a)for a,x,t,q in along if q<=0]
    spin[k]=dict(moving_intervals=len(along),opposite_or_static=wrong,
        sign_matches=len(along)-len(wrong),example_rows=[a for a in along if a[0] in (157,181,205,589,641)])
    print(k,'contact',len(wrong),'/',len(ticks),'example',spin[k]['example_rows'][:1],flush=True)
# Describe end-to-end direction using each tyre, not an empty's origin.
def selected(z):return {f:z[f-1].round(6).tolist() for f in samples}
def endpoint(rows,a,b):return float(np.max(np.abs(rows[a-1]-rows[b-1])))
changes={k:(a[336]-a[240]).round(6).tolist() for k,a in centres.items()}
print('Aircraft-space retraction displacement',changes,flush=True)
assert all(z<0 if k.startswith('Main')else z>0 for k,(z,_,_) in changes.items())
assert all(dz>0 for _,_,dz in changes.values())
assert all(abs(centres[k][336,1])<abs(centres[k][240,1])for k in ('MainL','MainR'))
returns={}
for part,a,b in [('Canopy',25,145),('FinRear',349,445),('FrontSupport',241,565),
     ('FrontCarrier',145,233),('MainSupport_L',241,565),('MainSupport_R',241,565)]+[
     (name+'_'+d,241,565)for name in ('MainLeaf','FrontLeaf','FrontDoor')for d in 'LR']+[
     (u+'Edge_'+d,349,445)for u in ('Inner','Outer')for d in 'LR']:
    mat=body[:,index['CTRL_TJ_'+part]]
    if part=='FrontCarrier':
        # Steering is local to a support whose loaded height changes.
        mat=np.linalg.inv(body[:,index['CTRL_TJ_FrontSupport']])@mat
    returns[part]=endpoint(mat,a,b)
for d in 'LR':
    returns['AirBrake_'+d]=endpoint(body[:,index['SM_TJ_AirBrake_'+d]],577,657)
returns['Frame 1 and 673 root']=endpoint(root_matrices,1,673)
print('Largest endpoint change',max(returns.items(),key=lambda a:a[1]))
report=dict(sha256=version['sha256'],script=sha(__file__),presentation=setting,
    actions=actions,channels=len(channels),aircraft_objects=len(objects),rigid_children=len(rigid),brake_attachments=tip_error,
    frames=s.frame_end,reverse_frames=s.frame_end,world_difference=max_pose,channel_difference=max_channel,
    reverse_mismatches=bad,max_rigid_matrix_error=float(max(shifts)),returned_matrix_error=returns,
    tyre_centres_body={k:selected(a)for k,a in centres.items()},displacement_241_to_337=changes,
    root_height=selected(root_matrices[:,2,3]),labels=['Main wheel','Front wheel','Carrier','Canopy','Brake L','Brake R'],
    visual_angles_degrees=selected(np.degrees(trace)),image_travel=spin,
    limits='Evaluates every integer in both orders in a disposable copy. World matrices cover the enabled children of the aircraft root. Values cover all action owners including review stage and shader nodes. Wheel check follows the lowest mesh vertices over one frame in the moving-floor studio. It tests visual direction along X only. Contact speed, lateral slip, loading, subsample motion, physical behaviour and continuous visibility are outside this check.')
assert all(not v['opposite_or_static']for v in spin.values())
assert not bad and max(shifts)<1e-5 and max(returns.values())<1.e-5
assert s.frame_current==1 and sha(source)==version['sha256']
with (out/('scrub-'+setting+'.json')).open('x')as file:json.dump(report,file,indent=1);file.write('\n')
