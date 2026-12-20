"""Read-only reopen, card, stance, lamp and visible pose checks.
Run on the exact selected Blender study, -- 08 or -- 10. Numbers describe artwork.
"""
import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector
root=Path.cwd()
evidence=root/'production/evidence'
code,=sys.argv[sys.argv.index('--')+1:]
assert code in {'08','10'} and bpy.app.background
base=evidence/('mac-visual-r'+code)
source=Path(bpy.data.filepath)
def read(f):return json.loads(f.read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def block(data):return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def close(a,b):return abs(a-b)<.00001
proof=read(base/'study.json');file=read(source.parent/'study.json')
assert (base/proof['file']).resolve()==source and sha(source)==proof['sha256']==file['sha256']
assert sha(root/'Tejas-Mk1.blend')==file['accepted_master_sha256']==read(evidence/'P5-r04/study.json')['sha256']
scene=bpy.context.scene
control=scene.objects['TJ • Root']
assert scene.frame_current==1 and control['revision']=='P5-r04'
pair=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert pair.exclude and not bpy.data.libraries
assert not bpy.utils.blend_paths(absolute=True,packed=False,local=True)
images={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file}
assert images==read(source.parent/'reopen.json')['packed']
original=read(evidence/'mac-visual-r06/reopen.json')
assert all(images[k]==v for k,v in original['packed'].items())
cam=scene.camera
assert cam.name=='Review • Eye' and cam.parent==control
assert (cam.location-Vector((2.913,0,2.681))).length<1e-5
assert close(math.degrees(cam.data.angle_x),92)
actions={}
for a in bpy.data.actions:
    actions[a.name]=[[f.data_path,f.array_index,[(list(pt.co),pt.interpolation,list(pt.handle_left),list(pt.handle_right))
        for pt in f.keyframe_points]]for L in a.layers for st in L.strips for bag in st.channelbags for f in bag.fcurves]
signatures=block({k:block(a)for k,a in actions.items()})
assert signatures==file['after']['actions']==original['verified']['actions']
render_names=('Front_LTyre','Front_RTyre','Main_LTyre','Main_RTyre','Nose','NoseFine','Rim','Wing_L','Wing_R','TipCap_L','TipCap_R','Fin','FinRear','Canopy','MainDoor_L','MainDoor_R')
def obj(n):return scene.objects['SM_TJ_'+n]
def bounds(mesh,inv,dg):
    o=mesh.evaluated_get(dg)
    transform=inv@o.matrix_world
    m=o.to_mesh()
    try:
        pts=[transform@v.co for v in m.vertices]
        return [[round(min(q),6),round(max(q),6)]for q in zip(*pts)]
    finally:o.to_mesh_clear()
keyframes=[1,73,110,145,169,217,241,274,289,306,337,349,373,397,421,445,469,500,517,532,565,601]
frames={}
for f in keyframes:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    inv=control.matrix_world.inverted()
    lenses=[obj('LightGlass_'+side).active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value for side in ['L','R']]
    names=render_names if f==1 else (*render_names[:4],*render_names[-4:])
    frames[f]=dict(root_z=control.matrix_world.translation.z,lens_material=lenses,local_bounds={k:bounds(obj(k),inv,dg) for k in names})
assert frames[145]['lens_material']==[6.,6.] and frames[169]['lens_material']==[0.,0.]
def contact(f):
    d=frames[f]
    return {name:round(d['local_bounds'][name][2][0]+d['root_z'],6)for name in render_names[:4]}
def error(f,g,names):
    a,b=frames[f]['local_bounds'],frames[g]['local_bounds']
    return max(abs(v-w)for k in names for p,q in zip(a[k],b[k]) for v,w in zip(p,q))
comparisons={str(f)+'-'+str(g):error(f,g,(*render_names[:4],*render_names[-3:])) for f,g in [(1,601),(241,565),(274,532),(289,517),(306,500),(337,469)]}
park=frames[1]['local_bounds']
spans=dict(nose_to_rim=park['Nose'][0][1]-park['Rim'][0][0],fine_point_to_rim=park['NoseFine'][0][1]-park['Rim'][0][0],
    wing=park['Wing_L'][1][1]-park['Wing_R'][1][0],caps=park['TipCap_L'][1][1]-park['TipCap_R'][1][0],
    parked_contact_to_crown=park['Fin'][2][1]-min(park[k][2][0]for k in render_names[:4]))
assert all(abs(x)<.00001 for f in [1,601] for x in contact(f).values())
scene.frame_set(1)
assert pair.exclude and not bpy.data.libraries and sha(source)==proof['sha256']
report=dict(file=proof['file'],sha256=proof['sha256'],script=sha(Path(__file__)),blender=bpy.app.version_string,
    master_sha256=sha(root/'Tejas-Mk1.blend'),packed=images,actions=len(actions),action_digest=signatures,external=[],
    objects=len(scene.objects),start_frame=scene.frame_current,tanks_on_open=False,role='Model-space shape and saved poses only. No physical dimensions or runtime validation.',
    installed_camera=dict(local=list(cam.location),rotation=list(cam.rotation_euler),angle_x=cam.data.angle_x),
    world_contact={str(k):contact(k)for k in [1,601]},measured_spans=spans,pose_bounds_deltas=comparisons,
    comparison='Maximum axis-aligned bounds difference on the four tyre meshes, main doors and canopy in aircraft coordinates. The rotation of a wheel can move a sampled rim vertex. Inspect renders to assess the result.',poses=frames)
with (base/'checks.json').open('x')as fh:json.dump(report,fh,ensure_ascii=False,indent=1)
print('REOPEN',proof['sha256'][:16],len(images),len(actions),len(scene.objects))
print(contact(1),contact(601),spans,comparisons)
