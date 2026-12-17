"""Reopen a published branch with both configurations in a temporary process.
The front-position and UV tests follow assembly/inspect_finish.py for comparison.
The model file is never saved by this script. Run from this project only.
"""
import bpy,bmesh,sys,hashlib,json,collections,math,zipfile
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
from pathlib import Path
src=Path(bpy.data.filepath)
base=Path.cwd()/'production'
assert bpy.app.background and src.parent in (base,base.parent)
r=bpy.context.scene.objects['TJ • Root']['revision']
out=base/'evidence'/r
info=json.loads((out/'study.json').read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot_digest(name):
    # Compare the open file and its parent to the frozen artwork, even after consolidation.
    if (base/name).is_file():
        return digest(base/name)
    with zipfile.ZipFile(base/'history/retired-builds.zip') as archive:
        return hashlib.sha256(archive.read('production/'+name)).hexdigest()
assert info['sha256']==digest(src)==snapshot_digest('Tejas-'+r+'.blend')
parent=json.loads((base/'evidence/P4-r10/study.json').read_text())
old=json.loads((base/'evidence/P5-r02/study.json').read_text())
immediate=json.loads((base/'evidence'/Path(info['source']).stem[6:]/'study.json').read_text())
assert snapshot_digest(info['source'])==info['source_sha256']==immediate['sha256']
if r=='P5-r04':assert immediate['source_sha256']==old['sha256'] and info['changed_since_hold']==['SM_TJ_TankBlend_L','SM_TJ_TankBlend_R']
s=bpy.context.scene
assert s.frame_current==s.frame_start==1 and s.frame_end==601
aircraft=bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1']
lc=aircraft.children['10  |  Tank pair']
optional=lc.collection.objects
assert len(optional)==6 and lc.exclude and not any(o.visible_get()for o in optional)
assert all(optional['SM_TJ_Tank'+tag+'_L'].data==optional['SM_TJ_Tank'+tag+'_R'].data for tag in ['Shell','Blend','Graphic'])
lc.exclude=False
bpy.context.view_layer.update()
assert all(o.visible_get()and not o.hide_render for o in optional)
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

objects=model()
camera=[o for o in sc.objects if o.type=='CAMERA']
cutters=[o for o in sc.objects if o.type in ('MESH','CURVE') and o.hide_render]
rep={'sha256':digest(src),'visible_objects':len(objects),'types':dict(collections.Counter(o.type for o in objects)),'root':root.name,'cutters':[o.name for o in cutters],'cameras':[o.name for o in camera],'libraries':len(bpy.data.libraries),'front_against_r09':nose,'nose_match':nose==parent['source_nose']}
issues=[]
assert len(camera)==1 and len(cutters)==1 and len(bpy.data.scenes)==1 and not bpy.data.libraries
paths=bpy.utils.blend_paths(absolute=True,packed=False,local=True)
rep['unpacked_file_paths']=list(paths)
if paths:issues.append('unpacked file paths')
rep['loaded_art']={}
listed={z['name']:z for z in old['images']}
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

rep['clean_objects']=len(objects)-len(optional)
rep['clean_types']=dict(collections.Counter(o.type for o in objects if o.name not in optional))
rep['optional_default_off']=True
rep['optional_linked_meshes']=3
rep['active_controls']=len([o for o in s.objects if o.name.startswith('CTRL_TJ_')])
rep['timeline']=[s.frame_start,s.frame_end,s.render.fps]
assert all(info['packed'][n]==k[1]for n,k in rep['loaded_art'].items())
# Mesh-derived readings are bounds of the artwork only.
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
inv=root.matrix_world.inverted()
by_kind=collections.Counter()
allpts=[]
shape={}
normals={}
for o in objects:
    ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles()
    A=inv@ev.matrix_world
    p=[A@v.co for v in m.vertices]
    tris=[tuple(v.vertices)for v in m.loop_triangles]
    option=o.name in optional
    by_kind['optional' if option else 'base']+=len(tris)
    if not option:allpts.extend(p)
    shape[o.name[6:]]=(p,tris)
    if o.type=='MESH':
        bm=bmesh.new();bm.from_mesh(m)
        borders=sum(not e.is_manifold for e in bm.edges)
        opposed=sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
        broken=sum(p.area<1e-11 for p in m.polygons)
        if borders:normals[o.name]=borders
        if opposed or broken or (not borders and bm.calc_volume(signed=True)<0):
            issues.append('face orientation / area '+o.name)
        bm.free()
    ev.to_mesh_clear()
rep['evaluated_triangles']=dict(by_kind)
rep['open_mesh_boundary_counts']=normals
def measured(a):return [round(min(p[k] for p in a),5) for k in range(3)],[round(max(p[k] for p in a),5)for k in range(3)]
lo,hi=measured(allpts)
rep['parked_bounds_relative_to_root']=[lo,hi]
rep['parked_extents_with_accents']=[round(x-y,5)for x,y in zip(hi,lo)]
rep['landmarks']={n:measured(shape[n][0])for n in ('Nose','Rim','NoseFine','Fin','Wing_L','Wing_R','TankShell_L','TankShell_R','Main_LTyre','Main_RTyre')}
def tree(n):return BVHTree.FromPolygons(*shape[n],all_triangles=True)
rep['tank_contact']={}
for side in ('_L','_R'):
    a=tree('TankBlend'+side)
    b=tree('TankShell'+side)
    c=tree('Wing'+side)
    rep['tank_contact'][side]=dict(shell_blend=len(a.overlap(b)),blend_wing=len(a.overlap(c)),direct_shell_wing=len(b.overlap(c)))
    assert a.overlap(b) and a.overlap(c) and not b.overlap(c)
    # Check the upper cap against the top skin on each wing.
    v=shape['TankBlend'+side][0]
    margin=[]
    for p in v:
        hit,_,_,_=c.ray_cast(Vector((p.x,p.y,3.5)),Vector((0,0,-1)))
        if hit is not None:margin.append(hit.z-p.z)
    rep['tank_contact'][side]['above_skin_vertices']=sum(d<0 for d in margin)
    assert min(margin)>0
    # Body grille contact is a visual comparison, irrespective of the wing cut.
    offsets=[]
    for p in shape['Oval'+side][0]:
        h=obj('Body').ray_cast(Vector((p.x,2 if side=='_L' else -2,p.z)),Vector((0,-1 if side=='_L' else 1,0)))
        assert h[0]
        offsets.append(abs(p.y)-abs(h[1].y))
    rep['grille_body_offsets'+side]=[round(min(offsets),6),round(max(offsets),6)]
    assert max(offsets)<.004 and min(offsets)>.0001
assert not issues and not no_uv and not degenerate and rep['nose_match'] and not rep['missing_previous_art_actions'] and not negative
rep['flags']=issues
rep['limits']='Root-space mesh bounds in Blender units are artwork dimensions only. Front check compares stored positions and 20 poses, excluding winding. Open sheet borders are intentional on skins, liners and decals. Checks exclude UV overlap, texel density and simulator behaviour. Triangle counts include evaluated curve and modifier geometry at frame 1. See the photos and both sides before judging shape.'
lc.exclude=True
bpy.context.view_layer.update()
assert not any(o.visible_get()for o in optional) and digest(src)==info['sha256']
target=out/'reopen.json'
if not target.exists():target.write_text(json.dumps(rep,indent=2,ensure_ascii=False)+'\n')
else:assert json.loads(target.read_text())==json.loads(json.dumps(rep))
print('REOPEN OK',src.name,rep['sha256'][:16],rep['clean_types'],rep['evaluated_triangles'],rep['parked_extents_with_accents'],rep['tank_contact'])
