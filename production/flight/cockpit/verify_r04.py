"""Read-only Blender check for a file built by refine.py, including scratch trials.
With -- record, write the missing evidence JSON once. Never save an open Blender file.
This is a geometry and provenance check. Use the comparison pictures for visual judgement.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

base=Path.cwd()
file=Path(bpy.data.filepath)
folder=file.parent
assert bpy.app.background
assert folder==base/'production/evidence/mac-cockpit-r04' or folder.parent==base/'.research/mac-r04/work'
d=json.loads((folder/'study.json').read_text())
source=base/d['direct_parent']
master=base/d['source']
old=json.loads((source.parent/'study.json').read_text())
studio=json.loads((base/'production/evidence/P5-r04/study.json').read_text())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def check_files():
    assert file.name==d['file'] and sha(file)==d['sha256']
    assert source.parent.name=='mac-cockpit-r03' and sha(source)==old['sha256']==d['direct_parent_sha256']
    assert sha(master)==studio['sha256']==d['source_sha256']
check_files()
new=set(d['r04_edits']['new'])
edited=set(d['r04_edits']['replaced_or_reshaped'])
retired=set(d['r04_edits']['retired'])
inside=set(d['interior'])
assert inside==set(old['interior'])|new
s=bpy.context.scene
assert s.frame_current==1 and (s.frame_start,s.frame_end)==(1,601)
assert s['Mac study']=='mac-cockpit-r04' and s.objects['TJ • Root']['revision']=='P5-r04'
assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude
assert not bpy.data.libraries
assert not list(bpy.utils.blend_paths(absolute=True,packed=False,local=True))
images={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file}
assert len(images)==11
assert all(images[k]==v for k,v in studio['packed'].items())
for info in d['screens'].values():
    assert images[info['image']]==info['sha256']
for field in ('screens','eye_root','cameras','presets','exterior_cameras','resolution'):
    assert d[field]==old[field]
cam=s.camera
assert cam.name=='Review • Eye' and (cam.location-Vector(d['eye_root'])).length<1.e-5
assert abs(math.degrees(cam.data.angle_x)-d['horizontal_fov_degrees'])<.01
report=dict(file=file.name,sha256=sha(file),direct_parent_sha256=sha(source),
            master_sha256=sha(master),frame=1,clean=True,external_dependencies=[],packed_images=images)
def tree(o):
    a=o.evaluated_get(graph)
    m=a.to_mesh()
    m.calc_loop_triangles()
    surf=BVHTree.FromPolygons([a.matrix_world@v.co for v in m.vertices],
        [tuple(p.vertices) for p in m.loop_triangles],all_triangles=True)
    a.to_mesh_clear()
    return surf

graph=bpy.context.evaluated_depsgraph_get()
count=0
flat=[]
bad=[]
tiny=[]
tiny_tris=[]
other_count=0
for n in sorted(inside|edited):
    o=s.objects[n]
    a=o.evaluated_get(graph)
    mesh=a.to_mesh()
    mesh.calc_loop_triangles()
    if any(t.area<1.e-12 for t in mesh.loop_triangles):tiny_tris.append(n)
    if n in inside:
        count+=len(mesh.loop_triangles)
    else:
        other_count+=len(mesh.loop_triangles)
    if n.startswith('SM_TJ_In_Display_') or n=='SM_TJ_CabinGlassEdge':
        assert len(mesh.polygons)==1
        if 'Display_' in n:assert len(mesh.uv_layers)==1
        flat.append(n)
    else:
        bm=bmesh.new()
        bm.from_mesh(mesh)
        if not all(e.is_manifold for e in bm.edges):bad.append(n)
        if any(f.calc_area()<1.e-12 for f in bm.faces):tiny.append(n)
        bm.free()
    a.to_mesh_clear()
report['interior_geometry']=dict(study_objects=len(inside),evaluated_study_triangles=count,
    edited_exterior_proxies=len(edited-inside),evaluated_proxy_triangles=other_count,
    intentional_single_faces=flat,other_open_meshes=bad,sub_threshold_faces=tiny,sub_threshold_triangles=tiny_tris)
print('Evaluated meshes',count,other_count,'Unexpected open or tiny',bad,tiny,tiny_tris,flush=True)
assert len(flat)==4 and not bad and not tiny and not tiny_tris

# Keep screen position, artwork and actual visibility as separate questions.
# Follow rays to points inside the existing two large faces and the lower face.
corners={}
visible={}
for name in flat:
    if 'Display_' not in name:continue
    o=s.objects[name]
    xyz=[o.matrix_world@v.co for v in o.data.vertices]
    uv=[world_to_camera_view(s,cam,v)for v in xyz]
    corners[name]=[[round(t.x*1920),round((1-t.y)*1080)]for t in uv]
    eye=cam.matrix_world.translation
    hits={}
    for i in range(21):
        for j in range(21):
            a,b=(i+.5)/21,(j+.5)/21
            target=xyz[0].lerp(xyz[1],a).lerp(xyz[3].lerp(xyz[2],a),b)
            ok,_,_,_,obj,_=s.ray_cast(graph,eye,(target-eye).normalized(),distance=2)
            key=obj.name if ok else 'none'
            hits[key]=hits.get(key,0)+1
    visible[name]=hits
    if not name.endswith('centre'):assert hits=={name:441},(name,hits)
report['forward_projected_corners_px']=corners
report['eye_to_face_grid_first_hits']=visible
assert corners==json.loads((source.parent/'reopen.json').read_text())['forward_projected_corners_px']
print('Screen samples',visible,flush=True)

# Inspect visible meshes, including legacy shapes used by the new study.
# Compare the moving bow fittings to all fixed shapes, and the full moving
# canopy to all study meshes, in both the parked and every integer opening pose.
visible_art=[o for o in s.objects if o.name.startswith('SM_TJ_') and o.type in ('MESH','CURVE')
         and o.name!='SM_TJ_CockpitCut' and not o.hide_render]
moving=[o for o in visible_art if o.parent==s.objects['CTRL_TJ_Canopy']]
fixed={o.name:tree(o) for o in visible_art if o not in moving}
assert set(o.name for o in moving)&new=={'SM_TJ_In_Visor'+post+'_'+side for post in ('','Mount')for side in 'LRC'}
fixed_study={n:t for n,t in fixed.items() if n in inside|edited}
def touching(name,subset):
    ref=fixed[name] if name in fixed else tree(s.objects[name])
    return sorted(k for k,v in subset.items() if k!=name and ref.overlap(v))
contacts={}
for name in ('Body','Screen','Sill_L','Sill_R','Bow','AftFrame','CabinGlassEdge',
             'HeadPad','Backrest','Cushion','Bolster_L','Bolster_R'):
    contacts[name]=touching('SM_TJ_'+name,fixed_study)
    if name in ('Body','Screen','Sill_L','Sill_R','Bow','AftFrame'):
        assert contacts[name]==(['SM_TJ_Coaming'] if name=='Body' else []),(name,contacts[name])
assert set(contacts['CabinGlassEdge'])=={'SM_TJ_In_Brace'+t+'_'+k for t in ('','Flanges')for k in 'LR'}
for name in ('HeadPad','Backrest','Cushion','Bolster_L','Bolster_R'):
    assert all(not k.startswith('SM_TJ_In_') or
               '11F · Head box and webbing' in [c.name for c in s.objects[k].users_collection]
               for k in contacts[name]),(name,contacts[name])
report['stationary_surface_contacts']=contacts
hits=[]
sweep=[1,*range(25,74)]
for frame in sweep:
    s.frame_set(frame)
    graph=bpy.context.evaluated_depsgraph_get()
    for o in moving:
        surf=tree(o)
        for name,static in (fixed if o.name in new else fixed_study).items():
            if surf.overlap(static):hits.append([frame,o.name,name])
s.frame_set(1)
report['canopy_sweep']=dict(frames=sweep,moving=sorted(o.name for o in moving),
    fixed_art_count=len(fixed),fixed_study_count=len(fixed_study),crossings=hits)
assert not hits,hits[:16]

# Do not assume a name proves that its geometry or transforms survived.
# Include parent, modifier settings and material assignment in the comparison.
def fingerprint(o):
    h=hashlib.sha256()
    def put(*items):
        h.update(str(items).encode())
    put(o.type,o.parent.name if o.parent else '',o.hide_render,o.hide_viewport)
    if o.type=='MESH':
        for v in o.data.vertices:put(tuple(v.co))
        for p in o.data.polygons:put(tuple(p.vertices),p.material_index,p.use_smooth)
        for uv in o.data.uv_layers:
            put(uv.name)
            for item in uv.data:put(tuple(item.uv))
    elif o.type=='CURVE':
        put(o.data.bevel_depth,o.data.bevel_resolution)
        for sp in o.data.splines:
            put(sp.type,sp.use_cyclic_u)
            for p in sp.points:put(tuple(p.co))
            for p in sp.bezier_points:put(tuple(p.co),tuple(p.handle_right),tuple(p.handle_left))
    for m in o.modifiers:
        put(m.type,m.name,m.show_render,m.show_viewport)
        for key in ('width','segments','harden_normals','angle_limit','weight','keep_sharp','thickness'):
            if hasattr(m,key):put(key,getattr(m,key))
    for slot in o.material_slots:put(slot.link,slot.name)
    return h.hexdigest()

def names(scene):
    return {o.name for o in scene.objects if o.name.startswith(('SM_TJ_','CTRL_TJ_','TJ • Root'))}
samples=(1,25,37,49,61,73,121,145,169,217,241,289,337,373,421,517,565,601)
legacy=sorted(names(s)-inside)
retained=sorted(names(s)-(new|edited))
def snapshot(scene,sets):
    scene.frame_set(1)
    shapes={n:fingerprint(scene.objects[n])for n in sorted(names(scene))}
    poses=[hashlib.sha256()for _ in sets]
    for f in samples:
        scene.frame_set(f)
        for nameset,h in zip(sets,poses):
            for n in nameset:
                mat=scene.objects[n].matrix_world
                h.update(str([round(v,6)for row in mat for v in row]).encode())
    scene.frame_set(1)
    return shapes,[h.hexdigest()for h in poses]
def reopen(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    return bpy.context.scene
art,child_poses=snapshot(s,[legacy,retained])
s=reopen(source)
parent,old_poses=snapshot(s,[legacy,retained])
actual_new=art.keys()-parent.keys()
actual_remove=parent.keys()-art.keys()
actual_diff={n for n in art.keys()&parent.keys() if art[n]!=parent[n]}
print('Observed',len(actual_new),len(actual_remove),len(actual_diff),'manifest deviations',actual_diff^edited,flush=True)
assert actual_new==new and actual_remove==retired and actual_diff==edited
assert child_poses==old_poses
graph=bpy.context.evaluated_depsgraph_get()
assert tree(s.objects['SM_TJ_Body']).overlap(tree(s.objects['SM_TJ_Coaming']))
report['r03_comparison']=dict(unchanged_shapes=len(retained),added=sorted(actual_new),
    edited=sorted(actual_diff),retired=sorted(actual_remove),retained_pose_hash=child_poses[1],
    shared_coaming_to_body_contact=True)
s=reopen(master)
parent_art,baseline_poses=snapshot(s,[legacy])
diff={n for n in parent_art if n in art and parent_art[n]!=art[n]}
glass={'SM_TJ_Canopy','SM_TJ_Screen'}
assert set(parent_art)-set(art)==retired
assert diff==(edited-inside)|glass,diff^((edited-inside)|glass)
assert child_poses[0]==baseline_poses[0]
report['P5_comparison']=dict(master_items=len(parent_art),retained_transforms=len(legacy),
    inherited_glass_material_overrides=sorted(glass),sampled_poses=samples,
    sampled_pose_hash=child_poses[0],matches_master=True)
report['limits']=('Triangle surface tests at sampled poses cannot establish continuous clearance. '
    'Stationary trim, upholstery, side plates and support faces meet or nest intentionally. '
    'Screen rays check obstruction from one position only. Review actual renders for readability '
    'and source photographs for visual plausibility. No physical fit or flight validation.')
check_files()
dest=folder/'reopen.json'
if sys.argv[-1]=='record':
    assert not dest.exists()
    dest.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
elif dest.exists():
    assert json.loads(dest.read_text())==json.loads(json.dumps(report))
print('Verified study, direct parent, P5 lineage, display positions, pose samples and canopy sweep')
