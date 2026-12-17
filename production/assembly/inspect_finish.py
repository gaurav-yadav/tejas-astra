"""Examine the actual saved artwork in a clean background session.
Verifies root, UV support, material links and packed bytes, never saves the scene.
"""
import bpy,sys,json,hashlib,collections
import numpy as np
from pathlib import Path
src=Path(bpy.data.filepath)
base=Path.cwd()/'production'
r=bpy.context.scene.objects['TJ • Root']['revision']
out=base/'evidence'/r
info=json.loads((out/'study.json').read_text())
assert bpy.app.background and r.startswith('P5-r')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert info['sha256']==digest(src)
parent=json.loads((base/'evidence/P4-r10/study.json').read_text())
assert digest(base/info['source'])==info['source_sha256']
assert info.get('finish_parent_sha256',info['source_sha256'])==parent['sha256']

s=bpy.context.scene
s.frame_set(1)
root=s.objects['TJ • Root']
def obj(name):return s.objects['SM_TJ_'+name]
def ctrl(name):return s.objects['CTRL_TJ_'+name]
def verts(a):
    if a.type=='MESH':return list(a.data.vertices)
    if a.type=='CURVE':return [p for sp in a.data.splines for p in sp.points]
    return []
def setpos(pt,v):
    if len(pt.co)==3:pt.co=v
    else:pt.co=(*v,pt.co[3])
def smooth(t):
    t=min(1,max(t,0))
    return t*t*(3-2*t)
def under(o,names):
    while o and o!=root:
        if o.name.startswith(names):return True
        o=o.parent
    return False
def front(o):return under(o,('CTRL_TJ_Front','CTRL_TJ_Light','SM_TJ_FrontWell','SM_TJ_FrontField','SM_TJ_FrontSill'))
def snapshot():
    group=sorted([o for o in s.objects if front(o)],key=lambda o:o.name)
    pixel=hashlib.sha256()
    for o in group:
        pixel.update(o.name.encode())
        for p in verts(o):pixel.update(str(tuple(round(k,7) for k in p.co)).encode())
    mats=hashlib.sha256()
    for f in [1,145,157,169,181,193,217,241,265,277,289,301,304,313,325,337,469,517,565,601]:
        s.frame_set(f)
        for o in group:mats.update(str(tuple(round(k,6)for row in o.matrix_world for k in row)).encode())
    s.frame_set(1)
    return dict(objects=len(group),geometry=pixel.hexdigest(),sampled_transforms=mats.hexdigest())

nose=snapshot()
print('Front checks',nose==parent['source_nose'])
sc=s
R=root
def model():return [o for o in sc.objects if o.name.startswith('SM_TJ_') and o.type in ('MESH','CURVE') and not o.hide_render]
def signature():
    H=hashlib.sha256()
    for o in sorted(model(),key=lambda o:o.name):
        if o.name.startswith('SM_TJ_FinStrip_'):continue
        H.update(o.name.encode())
        H.update(np.asarray(o.matrix_world,dtype=np.float32).tobytes())
        if o.type=='MESH':
            pts=np.empty(len(o.data.vertices)*3,dtype=np.float32)
            o.data.vertices.foreach_get('co',pts)
            H.update(pts.tobytes())
        else:
            for spline in o.data.splines:
                for p in list(spline.points)+list(spline.bezier_points):H.update(np.array(p.co[:],dtype=np.float32).tobytes())
    return H.hexdigest()

objects=model()
camera=[o for o in sc.objects if o.type=='CAMERA']
cutters=[o for o in sc.objects if o.type in ('MESH','CURVE') and o.hide_render]
rep={'sha256':digest(src),'visible_objects':len(objects),'types':dict(collections.Counter(o.type for o in objects)),'root':root.name,'cutters':[o.name for o in cutters],'cameras':[o.name for o in camera],'libraries':len(bpy.data.libraries),'front_against_r09':nose,'nose_match':nose==parent['source_nose'],'rest_position_digest_match':signature()==info['position_digest']}
issues=[]
assert len(camera)==1 and len(cutters)==1 and len(bpy.data.scenes)==1 and not bpy.data.libraries
paths=bpy.utils.blend_paths(absolute=True,packed=False,local=True)
rep['unpacked_file_paths']=list(paths)
if paths:issues.append('unpacked file paths')
rep['loaded_art']={}
listed={z['name']:z for z in info['images']}
for img in bpy.data.images:
    if img.source!='FILE':continue
    assert img.packed_file
    sha=hashlib.sha256(img.packed_file.data).hexdigest()
    assert sha==listed[img.name]['source_sha256']
    assert list(img.size)==listed[img.name]['size'] and img.size[0]>0
    rep['loaded_art'][img.name]=[list(img.size),sha]
assert len(rep['loaded_art'])==len(listed)==8
dg=bpy.context.evaluated_depsgraph_get()
uv_count=collections.Counter()
uvhits=collections.Counter()
unused=[]
degenerate=[]
no_uv=[]
npixels=0
area=collections.defaultdict(float)
faces=collections.Counter()
negative=[]
for o in objects:
    a=o
    while a is not None and a!=root:a=a.parent
    if a!=root:issues.append('unparented '+o.name)
    if o.matrix_world.to_3x3().determinant()<=0:negative.append(o.name)
    for mat in o.data.materials:
        if not mat or not mat.node_tree:
            issues.append('empty material '+o.name)
            continue
        for nd in mat.node_tree.nodes:
            if nd.type=='UVMAP':
                if o.type!='MESH' or nd.uv_map not in o.data.uv_layers:issues.append(o.name+' / '+nd.uv_map)
                else:uvhits[nd.uv_map]+=1
    ev=o.evaluated_get(dg)
    m=ev.to_mesh()
    if not m.uv_layers or not m.uv_layers.active:no_uv.append(o.name)
    if any(not np.isfinite(tuple(p.normal)).all() for p in m.polygons):issues.append('normal '+o.name)
    ev.to_mesh_clear()
    if o.type!='MESH':continue
    mesh=o.data
    assert 'UV_Base' in mesh.uv_layers
    sheet=o['Base sheet']
    uv_count[sheet]+=1
    xy=np.empty((len(mesh.loops),2),dtype=np.float32)
    mesh.uv_layers['UV_Base'].data.foreach_get('uv',xy.ravel())
    assert np.isfinite(xy).all() and xy.max()<=1.0001 and xy.min()>=-.0001
    k=np.arange(len(xy))+1
    for p in mesh.polygons:k[p.loop_start+p.loop_total-1]=p.loop_start
    xy=xy.astype('float64')
    wt=xy[:,0]*xy[k,1]-xy[k,0]*xy[:,1]
    for p in mesh.polygons:
        val=abs(wt[p.loop_start:p.loop_start+p.loop_total].sum())/2
        area[sheet]+=float(val);faces[sheet]+=1
        if val<=1e-12:degenerate.append([o.name,p.index])
rep['no_uv_evaluated']=no_uv
rep['base_uv_meshes']=dict(uv_count)
rep['base_uv_face_count']=dict(faces)
rep['summed_uv_area']={k:round(v,6)for k,v in area.items()}
rep['zero_uv_faces']=degenerate
rep['paint_nodes_resolved']=dict(uvhits)
rep['negative_scales']=negative
rep['missing_previous_art_actions']=sorted(set(a for a in parent['actions']if a.startswith('AN_TJ_'))-set(a.name for a in bpy.data.actions if a.users))
rep['main_panels']={}
for side in ['L','R']:
    panel=obj('MainDoor_'+side)
    uv=panel.data.uv_layers['UV_Covers']
    signatures=set()
    for f in (1,241,265,289,313,337,469,493,517,541,565,601):
        s.frame_set(f)
        a=np.empty(len(uv.data)*2,dtype='f')
        uv.data.foreach_get('uv',a)
        signatures.add(hashlib.sha256(a.tobytes()).hexdigest())
    rep['main_panels'][side]={'parent':panel.parent.name,'material':panel.data.materials[0].name,'uv_fingerprints':len(signatures)}
    assert len(signatures)==1 and panel.data.materials[0].name=='M_TJ_DoorDigits'
rep['lens_strength']={}
for f in (1,110,145,157,169,241,601):
    s.frame_set(f)
    rep['lens_strength'][f]=bpy.data.materials['M_TJ_Lens'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
s.frame_set(1)
rep['flags']=issues
rep['limits']='UV availability and projected polygon areas on the editable source only. Curves generate UVs on evaluation. No texel, self-overlap, triangle winding or target mip guarantee. Appearance requires visual review.'
print('Base',uv_count,faces,'degen',len(degenerate),'missing',len(no_uv),'flags',issues[:4])
print('Negative scales',negative[:5],'position',rep['rest_position_digest_match'])
print('Assets',rep['unpacked_file_paths'],'lens',rep['lens_strength'])
assert digest(src)==info['sha256']
target=out/'reopen.json'
if not target.exists():target.write_text(json.dumps(rep,indent=2,ensure_ascii=False)+'\n')
else:assert json.loads(target.read_text())==json.loads(json.dumps(rep))
assert not issues and not no_uv and not degenerate and rep['nose_match'] and rep['rest_position_digest_match'] and not rep['missing_previous_art_actions']
print('REOPEN OK',src.name,rep['sha256'][:16])

