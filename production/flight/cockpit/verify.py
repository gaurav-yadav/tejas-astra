"""Reopen a Mac study from disk. Validate lineage and visual fit, never modify either .blend."""
import bpy, bmesh, json, hashlib, sys, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
base=Path.cwd()
child=Path(bpy.data.filepath)
out=child.parent
assert bpy.app.background and out.parent==base/'production/evidence' and out.name.startswith('mac-cockpit-r')
record=json.loads((out/'study.json').read_text())
source=base/record['source']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert source==base/'Tejas-Mk1.blend' and digest(source)==record['source_sha256']
assert child==out/record['file'] and digest(child)==record['sha256']
dst=out/'reopen.json'
assert not dst.exists()
def fingerprint(obj):
    h=hashlib.sha256()
    def add(x):h.update(str(x).encode())
    add((obj.name,obj.type,obj.parent.name if obj.parent else '',obj.hide_render))
    if obj.type=='MESH':
        for v in obj.data.vertices:add(tuple(v.co))
        for p in obj.data.polygons:add((tuple(p.vertices),p.material_index))
    elif obj.type=='CURVE':
        add((obj.data.bevel_depth,obj.data.bevel_resolution))
        for sp in obj.data.splines:
            for v in sp.points:add(tuple(v.co))
            for v in sp.bezier_points:add((tuple(v.co),tuple(v.handle_right),tuple(v.handle_left)))
    for mod in obj.modifiers:add((mod.name,mod.type))
    return h.hexdigest()
samples=(1,25,37,49,61,73,121,145,169,217,241,289,337,373,421,517,565,601)
def original():
    s=bpy.context.scene;s.frame_set(1)
    names=sorted(o.name for o in s.objects if o.name not in record['interior'] and o.name.startswith(('SM_TJ_','CTRL_TJ_','TJ • Root')))
    meshes={n:fingerprint(s.objects[n]) for n in names}
    matrices=hashlib.sha256()
    for f in samples:
        s.frame_set(f)
        for n in names:
            matrices.update(str([round(k,6) for row in s.objects[n].matrix_world for k in row]).encode())
    s.frame_set(1)
    return meshes,matrices.hexdigest()
def packed():
    return {im.name:hashlib.sha256(im.packed_file.data).hexdigest()for im in bpy.data.images if im.packed_file}
s=bpy.context.scene
assert s.frame_current==1 and s.frame_start==1 and s.frame_end==601 and s.camera.name=='Review • Eye'
assert bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair'].exclude
assert not bpy.data.libraries
assert not list(bpy.utils.blend_paths(absolute=True,packed=False,local=True))
assert len(packed())==11
reference=json.loads((base/'production/evidence/P5-r04/study.json').read_text())
assert all(packed()[key]==val for key,val in reference['packed'].items())
for item in record['screens'].values():assert packed()[item['image']]==item['sha256']
art,poses=original()
data=dict(file=child.name,sha256=digest(child),parent_sha256=digest(source),frame=1,frames=601,clean=True,
          original_images=8,packed_display_images=3,external_dependencies=[],original_items=len(art),
          sampled_pose_frames=samples,sampled_pose_digest=poses,provisional_eye_root=record['eye_root'])
cam=s.camera
assert abs(math.degrees(cam.data.angle_x)-record['horizontal_fov_degrees'])<.01
assert (cam.location-V(record['eye_root'])).length<.0001
dg=bpy.context.evaluated_depsgraph_get()
def tree(o):
    a=o.evaluated_get(dg);me=a.to_mesh();me.calc_loop_triangles()
    t=BVHTree.FromPolygons([a.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.loop_triangles],all_triangles=True)
    a.to_mesh_clear()
    return t
items=[s.objects[n]for n in record['interior']]
tris=0;flat=[];other=[]
for o in items:
    a=o.evaluated_get(dg);m=a.to_mesh();m.calc_loop_triangles();tris+=len(m.loop_triangles)
    if o.name.startswith('SM_TJ_In_Display_'):
        assert len(m.polygons)==1 and len(m.uv_layers)==1
        flat.append(o.name)
    else:
        bm=bmesh.new();bm.from_mesh(m)
        if not all(e.is_manifold for e in bm.edges):other.append(o.name)
        bm.free()
    a.to_mesh_clear()
data.update(interior_count=len(items),evaluated_interior_triangles=tris,intentional_single_faces=flat,other_open_meshes=other)
assert len(flat)==3 and not other
# Screen projections are pixel guides, not evidence of legibility.
footprints={}
for name in flat:
    o=s.objects[name]
    uv=[world_to_camera_view(s,cam,o.matrix_world@v.co)for v in o.data.vertices]
    assert all(v.z>0 for v in uv)
    footprints[name]=[[round(v.x*1920),round((1-v.y)*1080)]for v in uv]
data['forward_projected_corners_px']=footprints
fixed={o.name:tree(o) for o in items if o.name!='SM_TJ_In_ArchFixings'}
data['contacts_with_skin_sills_seat_or_glass']={}
for n in ('Body','Screen','CabinGlassEdge','Sill_L','Sill_R','Bow','Bolster_L','Bolster_R','HeadPad','Cushion'):
    shell=tree(s.objects['SM_TJ_'+n])
    hits=[k for k,t in fixed.items() if t.overlap(shell)]
    if hits:data['contacts_with_skin_sills_seat_or_glass'][n]=hits
data['canopy_sweep']={'frames':list(range(25,74)),'fixed_surface_crossings':[],'fastener_attachment':'parented to existing canopy control'}
moving=[o for o in s.objects if o.parent==s.objects['CTRL_TJ_Canopy'] and o.type in ('CURVE','MESH')]
assert 'SM_TJ_In_ArchFixings' in {o.name for o in moving}
for f in range(25,74):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
    for ob in moving:
        surface=tree(ob)
        for name,t in fixed.items():
            if surface.overlap(t):data['canopy_sweep']['fixed_surface_crossings'].append([f,ob.name,name])
data['canopy_sweep']['moving_names']=sorted(o.name for o in moving)
data['limitations']='Tests triangle surface crossings at integer poses only. Does not assess appearance, continuous clearance, interpenetration inside built-up stationary parts, or real dimensions.'
assert not data['contacts_with_skin_sills_seat_or_glass'] and not data['canopy_sweep']['fixed_surface_crossings']
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
parent_art,parent_poses=original()
changes=sorted(k for k in set(art)|set(parent_art) if art.get(k)!=parent_art.get(k))
data['original_shape_or_parent_changes']=changes
data['sampled_existing_motion_matches']=poses==parent_poses
assert not changes and poses==parent_poses,(changes,poses,parent_poses)
assert digest(child)==record['sha256'] and digest(source)==record['source_sha256']
dst.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('Verified reopen, retained artwork and sampled poses. No new fixed vs moving surface crossings.',tris,'evaluated interior triangles')
