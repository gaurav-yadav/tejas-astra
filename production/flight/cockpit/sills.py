"""Add two stationary inner liners to a copy of r02. Run with -- inspect or -- save.
All offsets are provisional artwork coordinates on the inherited curves.
"""
import hashlib
import json
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


base = Path.cwd()
source = Path(bpy.data.filepath)
mode = sys.argv[sys.argv.index('--') + 1]
assert mode in ('inspect', 'save')
assert bpy.app.background and source.parent == base / 'production/evidence/mac-cockpit-r02'
record = json.loads((source.parent / 'study.json').read_text())
assert record['file'] == source.name and record['sha256'] == digest(source)
assert record['sha256'] == '19f3f9118aee6e0b113bf48e4b33497c03e342eb81547917ea9a0bf6771afdae'
master = base / record['source']
assert digest(master) == record['source_sha256']
out = source.parent.parent / 'mac-cockpit-r03'
branch = out / 'Tejas-Mk1-cockpit-r03.blend'
if mode == 'save':
    assert not branch.exists() and not (out / 'study.json').exists()

scene = bpy.context.scene
assert scene.frame_current == 1 and scene['Mac study'] == source.parent.name
root = scene.objects['TJ • Root']
collection = bpy.data.collections['11E · Recesses and trim']
liners = []


def in_root(obj, xyz):
    return root.matrix_world.inverted() @ obj.matrix_world @ xyz


def strip(side, sign):
    edge = scene.objects['SM_TJ_CanopyFlange_' + side]
    path = [in_root(edge, p.co.xyz) for p in edge.data.splines[0].points]
    sill = scene.objects['SM_TJ_Sill_' + side]
    # The top vertex of each existing 40-point sill section defines the lower edge.
    crest = [in_root(sill, v.co) for v in list(sill.data.vertices)[10::40]]
    assert len(path) == 21 and len(crest) == 31
    # Stop before the forward bow and rear surround.
    path = path[1:-1]
    path[-1] = path[-1].lerp(path[-2], .22)
    # Fit the underside over the short pad already present on the right sill.
    if side == 'R':
        for x in [3.213, 3.208, 3.184]:
            i = next(i for i,(a,b) in enumerate(zip(path,path[1:])) if a.x > x > b.x)
            a,b = path[i:i+2]
            path.insert(i+1,a.lerp(b,(x-a.x)/(b.x-a.x)))
    vertices, faces = [], []
    for p in path:
        a,b = next((a,b) for a,b in zip(crest,crest[1:]) if a.x >= p.x >= b.x)
        lower = a.lerp(b,(p.x-a.x)/(b.x-a.x)).z + .00012
        if side == 'R' and 3.09 < p.x < 3.209:
            lower = max(lower, 2.36862)
        top = p.z + .003
        # A dark, rolled lip behind the existing flange. No movement or new glass.
        for offset,z in [(.023,lower), (.023,top-.002), (.022,top-.0005),
                         (.020,top), (.017,top), (.015,top-.0015), (.015,lower)]:
            vertices.append((p.x, p.y-sign*offset, z))
    n=7
    for i in range(0,len(vertices)-n,n):
        for k in range(n):
            a,b=i+k,i+(k+1)%n
            faces.append((a,b,b+n,a+n))
    faces += [tuple(range(n)),tuple(range(len(vertices)-n,len(vertices)))]
    name = 'SM_TJ_In_SillLiner_' + side
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.materials.append(bpy.data.materials['M_TJ_Study_Seal'])
    obj=bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    obj.parent=root
    obj['purpose']='Visual backing to the inner sill, inferred profile. Fixed to the cockpit.'
    liners.append(obj)


for side,sign in [('L',1),('R',-1)]:
    strip(side,sign)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()


def surface(obj):
    evaluated=obj.evaluated_get(dg)
    mesh=evaluated.to_mesh()
    tree=BVHTree.FromPolygons([evaluated.matrix_world @ v.co for v in mesh.vertices],
                              [tuple(p.vertices) for p in mesh.polygons])
    evaluated.to_mesh_clear()
    return tree


fixed=[surface(o) for o in liners]
other=[o for o in scene.objects if o.name.startswith('SM_TJ_') and o not in liners
       and o.type in ('CURVE','MESH') and o.name!='SM_TJ_CockpitCut' and not o.hide_render]
moving=[o for o in other if o.parent==scene.objects['CTRL_TJ_Canopy']]
contacts={}
for frame in [1,*range(25,74)]:
    scene.frame_set(frame)
    for obj in (other if frame==1 else moving):
        surf=surface(obj)
        for elem,liner in zip(fixed,liners):
            if surf.overlap(elem):
                contacts.setdefault((obj.name,liner.name),[]).append(frame)
scene.frame_set(1)
print('CONTACTS',contacts,'FIXED AND MOVING',len(other),len(moving))
if mode=='save':
    assert not contacts
    scene['Mac study']=out.name
    bpy.data.collections['11  |  Cockpit study · r02'].name='11  |  Cockpit study · r03'
    notes=bpy.data.texts['MAC • Seated review']
    notes.from_string(notes.as_string().replace(source.parent.name,out.name)+
                      'Two dark fixed liners back the closed canopy rim. Their profiles are visual estimates.\n')
    out.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(branch),compress=True,relative_remap=False,copy=True)
    record.update(revision=out.name, direct_parent=str(source.relative_to(base)),
                  direct_parent_sha256=record['sha256'], file=branch.name,sha256=digest(branch),
                  interior=sorted(record['interior']+[o.name for o in liners]),
                  liners=dict(objects=[o.name for o in liners],source='r02 closed flange paths and sill crowns',
                              stationary=True,pose_1_objects_tested=len(other),moving_objects_tested=len(moving),
                              moving_frames=[25,73],surface_crossings=[]))
    assert digest(source)==record['direct_parent_sha256'] and digest(master)==record['source_sha256']
    (out / 'study.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
    print('SAVED',branch,record['sha256'])
