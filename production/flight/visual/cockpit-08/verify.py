"""Compare a reopened C08 copy with Phase 7. Run in a fresh, isolated V80 process."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE),str(HERE.parent/'cockpit-07')]
import assemble
import appearance_guard
import seat_adapter
from build import scratch, require, MATERIAL, UV, TITLE
import forms
import cameras
import throttle
# These two existing checks guard the starting V80 copy at import time.
import seated
import variant

NAMES = {forms.PREFIX+key for key in forms.NAMES}
FRAMES = (1,25,73,97,145,220,241,289,337,373,425,469,517,565,577,601,625,657,673)


def open_copy(path):
    require(bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)=={'FINISHED'},
            'Cannot reopen '+path.name)
    require(Path(bpy.data.filepath).samefile(path) and not bpy.data.libraries,'Bad file or linked library')
    scene = bpy.context.scene
    require(scene.frame_current==1,'Expected a parked aircraft')
    return scene


def md(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()


def packed():
    return {img.name:[img.colorspace_settings.name,
                      [hashlib.sha256(f.packed_file.data).hexdigest() for f in img.packed_files]]
            for img in bpy.data.images if img.type not in ('RENDER_RESULT','COMPOSITING')}


def poses(scene):
    result = {}
    for frame in FRAMES:
        scene.frame_set(frame)
        result[frame] = md({o.name:[round(v,6) for row in o.matrix_world for v in row]
                            for o in scene.objects})
    scene.frame_set(1)
    return result


def face_points(scene):
    local = scene.objects['TJ • Root'].matrix_world.inverted()
    points = []
    for key in ('left','centre','right'):
        obj = scene.objects[forms.PREFIX+'Display_'+key]
        corners = [local @ obj.matrix_world @ v.co for v in obj.data.vertices]
        ordered = sorted(corners,key=lambda co:(-round(co.z,5),-co.y))
        points.extend([list(v) for v in ordered[:2 if key=='centre' else 4]])
    return points


def snapshot(scene):
    """Exclude only the replaced geometry, its slots, its modifiers and its C08 textures."""
    hierarchy = {o.name:[o.type,variant.name(o.parent),o.hide_render,o.hide_viewport,
                         sorted(c.name for c in o.users_collection),
                         variant.name(o.animation_data.action) if o.animation_data else None]
                 for o in scene.objects}
    same = [o for o in scene.objects if o.name not in NAMES]
    slots = {o.name:[variant.name(o.data),[(s.link,s.name) for s in o.material_slots],
                     [(m.type,m.name,m.show_viewport,m.show_render) for m in o.modifiers]] for o in same}
    meshes = {o.data.name:variant.mesh(o.data) for o in same if o.type=='MESH'}
    curves = {a.name:variant.curves(a) for a in bpy.data.actions}
    images = {key:value for key,value in packed().items() if not key.startswith('tj_c08_')}
    require(all(data[1] for data in images.values()),'Missing inherited texture')
    data = dict(objects=len(hierarchy),hierarchy=md(hierarchy),poses=poses(scene),actions=len(curves),
                keys=md(curves),meshes=len(meshes),geometry_uv=md(meshes),slots=md(slots),
                images=len(images),packed=md(images),anchors=seat_adapter.check(scene),
                camera_estimates=cameras.check(face_points(scene)),
                timeline=[scene.frame_start,scene.frame_end,scene.camera.name,scene.world.name,
                          scene.render.engine])
    return data,appearance_guard.fingerprint(scene,NAMES)


def triangles(scene):
    deps = bpy.context.evaluated_depsgraph_get()
    counts = {o.name:len(o.evaluated_get(deps).data.loop_triangles)
              for o in scene.objects if o.type=='MESH'}
    return dict(scene_mesh_sum=sum(counts.values()),stations=sum(counts[n] for n in NAMES),
                parts={n.removeprefix(forms.PREFIX):counts[n] for n in sorted(NAMES)})


def check_asset(scene,layout):
    """Validate shader channels and every face against the original authoring coordinates."""
    kit = forms.controls()
    maps = {k+'.png':['sRGB' if k=='tj_c08_controls' else 'Non-Color',[v]]
            for k,v in layout['files'].items()}
    require({k:v for k,v in packed().items() if k.startswith('tj_c08_')}==maps and len(maps)==4,
            'Texture data or colour profile mismatch')
    tiles = {(kind,mark):(x,y,w,h) for kind,mark,x,y,w,h in layout['tiles']}
    require(set(tiles)==kit.tiles(),'Wrong layout')
    mat = bpy.data.materials[MATERIAL]
    images = [n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE']
    require({img.name for img in images}==set(maps) and len(images)==4,'Shader source mismatch')
    for img in images:
        require(img.packed_file and img.filepath=='//Textures/'+img.name and
                list(img.size)==[layout['size']]*2,'Path or dimensions changed for '+img.name)
    require(mat.node_tree.nodes['Control atlas'].uv_map==UV and
            mat.node_tree.nodes.active.image.name=='tj_c08_controls.png','Active texture mismatch')
    require(mat.node_tree.nodes['H01 dimming'].node_tree==bpy.data.node_groups['H01 • Cockpit illumination'],
            'Detached from the lightplate')
    local = scene.objects['TJ • Root'].matrix_world.inverted()
    report = {}
    for key,shape in kit.parts.items():
        name = forms.PREFIX+key
        obj = scene.objects[name]
        mesh = obj.data
        require(obj.parent.name=='TJ • Root' and obj.active_material==mat and len(obj.material_slots)==1
                and not obj.modifiers and not obj.animation_data and len(mesh.uv_layers)==1
                and mesh.uv_layers.active.name==UV and mesh.uv_layers[UV].active_render,
                'Incorrect slot, UV or object binding on '+name)
        require(not any(poly.material_index for poly in mesh.polygons),'Off-slot polygon on '+name)
        require([tuple(f.vertices) for f in mesh.polygons]==shape.faces,'Topology changed '+name)
        xyz = np.array([local @ obj.matrix_world @ v.co for v in mesh.vertices])*1000
        require(np.max(np.abs(xyz-np.array(shape.vertices)))<.001,'Positions changed '+name)
        target = []
        for patch,loops in zip(shape.patches,shape.uvs,strict=True):
            x,y,w,h = tiles[patch]
            for u,v in loops:
                target.append([(x+.5+u*(w-1))/layout['size'],1-(y+.5+(1-v)*(h-1))/layout['size']])
        uv = mesh.uv_layers.active
        coords = np.empty(len(mesh.loops)*2,dtype=np.float32)
        uv.data.foreach_get('uv',coords)
        coords = coords.reshape(-1,2)
        require(np.max(np.abs(coords-np.asarray(target)))<1e-7,'Shifted or flipped UVs on '+name)
        require(0<coords.min() and coords.max()<1,'UV outside packed region '+name)
        tris = list(mesh.loop_triangles)
        require(len(tris)==shape.triangles() and min(t.area for t in tris)>1e-14,'Tiny triangle '+name)
        a,b,c = coords[np.array([tuple(t.loops) for t in tris])].transpose(1,0,2).astype('d')
        uv_area = np.abs((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])
        require(np.min(uv_area)>1e-14,'Collapsed triangle UV '+name)
        report[key] = dict(vertices=len(xyz),faces=len(mesh.polygons),triangles=len(tris),
                           shells=len(shape.solids),loops=len(coords))
    return report


def sweep(scene):
    """Intersect the actual grip triangles with nearby evaluated scene meshes in root space."""
    local = scene.objects['TJ • Root'].matrix_world.inverted()
    graph = bpy.context.evaluated_depsgraph_get()
    grip = scene.objects[forms.PREFIX+'PowerGrip']
    moving = [local @ grip.matrix_world @ v.co for v in grip.data.vertices]
    faces = [tuple(f.vertices) for f in grip.data.loop_triangles]
    def bounds(vertices):
        return [(min(s),max(s)) for s in zip(*vertices)]
    box = bounds(moving)
    box[0] = (box[0][0],box[0][1]+.001*throttle.TRAVEL_MM)
    neighbors = {}
    for obj in scene.objects:
        if obj==grip or obj.type!='MESH' or obj.hide_render:
            continue
        current = obj.evaluated_get(graph)
        mx = local @ current.matrix_world
        other = bounds([mx @ Vector(p) for p in current.bound_box])
        if any(left>high or right<low for (left,right),(low,high) in zip(box,other)):
            continue
        data = current.data
        if len(data.loop_triangles):
            neighbors[obj.name] = BVHTree.FromPolygons([mx @ v.co for v in data.vertices],
                [tuple(f.vertices) for f in data.loop_triangles],all_triangles=True)
    require({forms.PREFIX+'ConsoleReturn_L',forms.PREFIX+'AftBank_L'}<=neighbors.keys(),
            'Expected trim and guide in swept region')
    steps = round(throttle.TRAVEL_MM*2)+1
    for mm in np.linspace(0,throttle.TRAVEL_MM,steps):
        delta = Vector((.001*mm,0,0))
        tree = BVHTree.FromPolygons([v+delta for v in moving],faces,all_triangles=True)
        for name,other in neighbors.items():
            if tree.overlap(other):
                raise ValueError(f'Grip collision at {mm:g} model mm with {name}')
    return dict(samples=steps,travel_model_mm=throttle.TRAVEL_MM,neighbors=sorted(neighbors),intersections=0)


def framing(seat):
    """Count first-hit surface samples, including occlusion by the seat, sill and grip."""
    targets = {
        'Look down': ('PowerGrip','ToePad_L','ToePad_R','RailInsert_L','RailInsert_R'),
        'Throttle grip': ('PowerGrip','SidePanel_L'),
        'Throttle slot': ('PowerGrip','AftBank_L'),
        'Footwells': ('Footwell_L','ToePad_L','Footwell_R','ToePad_R'),
        'Left console': ('SidePanel_L','AftBank_L'),
        'Right console': ('SidePanel_R','RailInsert_R'),
        'Right rail': ('RailInsert_R','AftBank_R'),
    }
    require(set(seated.viewport.C08)==set(targets), 'Review all Studio control views')
    scene, cam = seat.rig.scene, seat.camera
    results = {}
    for view in [*targets,'Throttle slot']:
        full = view in results
        seat.view = view
        seat.rig.state.update(pitch=0.,roll=0.,throttle=float(full))
        seat.animate()
        seat.place_camera()
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        corners = cam.data.view_frame(scene=scene)
        ranges = [tuple(p[i] for p in corners) for i in (0,1)]
        eye, rotation = cam.matrix_world.translation, cam.matrix_world.to_3x3()
        counts = {k:0 for k in targets[view]}
        for x in range(80):
            for y in range(45):
                dx,dy = (min(v)+(max(v)-min(v))*t for v,t in zip(ranges,((x+.5)/80,(y+.5)/45)))
                ray = (rotation @ Vector((dx,dy,corners[0].z))).normalized()
                hit,_,_,_,obj,_ = scene.ray_cast(graph,eye,ray,distance=2.)
                if hit:
                    name = obj.name.removeprefix(forms.PREFIX)
                    if name in counts:
                        counts[name] += 1
        # This catches a blocked lens or missed target. Review the actual image separately.
        require(min(counts.values()) >= (3 if view=='Look down' else 32), (view,counts))
        results[view+(' full' if full else '')] = counts
    seat.rig.state['throttle'] = 0.
    seat.animate()
    return dict(grid=[80,45],first_hits=results)


def controls(scene,csv_path,output_dir):
    """Exercise the Studio preview's own control and display code, without a GUI or DCS."""
    with csv_path.open(encoding='utf8',newline='') as f:
        rows = list(csv.DictReader(f))
    require(len(rows)==33 and len({r['case'] for r in rows})==33,'Incomplete Windows Lua probe')
    scene.frame_set(241)
    view = seated.viewport
    with tempfile.TemporaryDirectory(dir=output_dir) as folder:
        state = dict(pitch=0.,roll=0.,throttle=0.)
        rig = SimpleNamespace(path=Path(folder)/'pose.json',scene=scene,state=state)
        reader = SimpleNamespace(active=True)
        with patch.object(view,'Exterior',return_value=None),patch.object(view,'keycaps'):
            seat = view.Studio(rig,reader,[])
        axes = seated.motion(seat)
        neutral = seated.matrices(seat)
        fixed = {k:np.array(scene.objects[k].matrix_world) for k in NAMES if not k.endswith('PowerGrip')}
        offsets = {}
        for row in rows:
            state.update((key,float(row[key])) for key in state)
            seat.animate()
            require(not seat.animate(),'Same input changed the pose twice')
            m = seated.matrices(seat)
            for name,original in fixed.items():
                require(np.allclose(original,scene.objects[name].matrix_world,rtol=0,atol=1e-6),
                        'Static control moved '+name)
            offset = state['throttle']*throttle.TRAVEL_MM
            local = np.eye(4)
            local[0,3] = offset*.001
            require(np.allclose(m['PowerGrip'],local @ neutral['PowerGrip'],rtol=0,atol=1e-6),
                    'Unexpected grip position '+row['case'])
            rx,ry = np.radians([13*state['roll'],-11*state['pitch']])
            cx,sx,cy,sy = np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry)
            turn = np.array([[cy,0,sy],[sx*sy,cx,-sx*cy],[-cx*sy,sx,cx*cy]])
            pivot = np.array([3.282,0,2.19])
            local[:3,:3] = turn
            local[:3,3] = pivot-turn @ pivot
            for key,rest in neutral.items():
                if key!='PowerGrip':
                    require(np.allclose(m[key],local @ rest,rtol=0,atol=2e-6),
                            'Unexpected centre stick transform '+key+' '+row['case'])
            offsets[row['case']] = round(offset,4)
        return dict(cases=len(rows),arguments=[601,602,603],fixed=len(fixed),axes=axes,
                    positions_model_mm=offsets,lamps=seated.lamps(seat),buffers=seated.displays(seat),
                    input_sha256=assemble.checksum(csv_path),framing=framing(seat))


def main():
    trial,layout_file,input_path,report = map(scratch,sys.argv[sys.argv.index('--')+1:])
    if report.exists() or report.suffix!='.json':
        raise FileExistsError('Choose a fresh report')
    assemble.inputs()
    parent = assemble.check_saved(assemble.OUTPUT)
    src = assemble.OUTPUT/assemble.AIRCRAFT
    result = dict(blender=bpy.app.version_string,aircraft_sha256=assemble.checksum(trial),
                  v80=parent['master'],phase7=parent['aircraft'],approval=parent['approval'])
    before = open_copy(src)
    same,appearance = snapshot(before)
    base_tris = triangles(before)
    print('C08 checked Phase 7 input',base_tris['stations'],flush=True)
    scene = open_copy(trial)
    require(scene.get('C08 parent')==parent['aircraft'] and scene.get('C08 revision')=='V81'
            and TITLE in bpy.data.texts,'Unexpected candidate metadata')
    after,final_look = snapshot(scene)
    diff = sorted(key for key in set(same)|set(after) if same.get(key)!=after.get(key))
    require(not diff,'Unexpected change to protected data '+str(diff))
    result['inherited'] = same
    result['shaders'] = appearance_guard.verify(appearance,final_look)
    result['triangles'] = dict(before=base_tris,after=triangles(scene))
    layout = json.loads(layout_file.read_text(encoding='utf8'))
    result['maps'] = layout['files']
    result['parts'] = check_asset(scene,layout)
    result['sweep'] = sweep(scene)
    result['studio'] = controls(scene,input_path,report.parent)
    require(assemble.checksum(trial)==result['aircraft_sha256'] and assemble.checksum(src)==parent['aircraft']
            and assemble.checksum(assemble.MASTER)==assemble.V80,'A source has changed')
    report.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf8')
    print('C08 VERIFIED',trial.name,len(result['parts']),'stations,',result['sweep']['samples'],
          'sweep samples,',result['studio']['cases'],'R3 test poses',flush=True)


if __name__=='__main__':
    main()
