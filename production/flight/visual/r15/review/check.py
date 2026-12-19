"""Probe the five evaluated display selections, static test art and added keycaps.
No driver expressions, no viewport or timeline playback dependence, no file save.
"""
import bpy,bmesh,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bisect import bisect_right

file=Path(bpy.data.filepath)
here=Path(__file__).parent
read=lambda path:json.loads(path.read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
scene=bpy.context.scene
assert bpy.app.background and scene.frame_current==1
study=read(file.with_name('study.json'))
assert sha(file)==study['sha256'] and sha(study['direct_parent'])==study['direct_parent_sha256']
base=file.parent.with_name('mac-visual-r13')
manifest=read(file.with_name('manifest.json'))
main=read(base/'manifest.json')
upper=read(file.with_name('inputs.json'))
lower=read(base/'inputs.json')
assert sha(file.with_name('manifest.json'))==study['changes']['manifest']
assert manifest['inputs']==sha(file.with_name('inputs.json'))
assert upper['baseline']==sha(base/'inputs.json')==main['inputs']
assert upper['samples']==lower['source']['samples.js']==sha(Path('production/flight/cockpit/instruments/samples.js'))
assert upper['author']==sha(here/'art.js') and manifest['packing']==sha(here/'pack.py')
assert manifest['sampling']==sha(here/'render.mjs')
times=[j['f']for j in lower['keys']]
assert times==[j['f']for j in upper['keys']]==main['samples']

def trees():
    found={}
    caps={}
    for name,record in study['changes']['mounts'].items():
        ob=scene.objects[name]
        mat=ob.material_slots[record['slot']].material
        assert mat.name==record['mat']
        mesh=ob.data
        uv=mesh.uv_layers[record['uv']]
        for pi in record['caps']:
            face=mesh.polygons[pi]
            pts=[uv.data[i].uv for i in face.loop_indices]
            assert face.material_index==record['slot'] and len(pts)==8
            for j in (0,1):assert abs(min(p[j]for p in pts))<1.e-6 and abs(max(p[j]for p in pts)-1)<1.e-6
            assert min((pts[(i+1)%8]-p).length for i,p in enumerate(pts))>.0001
        k=mat.name.removeprefix('M_TJ_Study15_')
        tree=mat.node_tree
        p=tree.nodes['Principled BSDF']
        tex=p.inputs['Emission Color'].links[0].from_node
        assert abs(p.inputs['Emission Strength'].default_value-study['changes']['emission'][k])<1.e-5
        assert tex.inputs[0].links[0].from_node==tree.nodes['Selected sample']
        assert tree.nodes['Selected sample'].inputs[0].links[0].from_node==tree.nodes['Footprint']
        assert tree.nodes['Footprint'].inputs[0].links[0].from_node.uv_map==record['uv']
        image=tex.image
        spec=manifest['maps'][k]
        assert list(image.size)==spec['shape'] and tex.extension=='EXTEND'
        assert hashlib.sha256(image.packed_file.data).hexdigest()==spec['image']
        caps[name]=len(record['caps'])
        if k in ('left','right'):
            ad=tree.animation_data
            bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
            assert len(bag.fcurves)==2 and not ad.drivers
            for curve in bag.fcurves:
                assert all(pt.interpolation=='CONSTANT' for pt in curve.keyframe_points)
                assert [int(pt.co.x) for pt in curve.keyframe_points]==[f for f,_ in spec['frames']]
        else:assert not tree.animation_data
        found['upper_'+k]=(tree,spec,upper['keys'],k)
    for k,spec in main['displays'].items():
        tree=scene.objects['SM_TJ_In_Display_'+k].material_slots[0].material.node_tree
        tex=tree.nodes['Study 02 • Film']
        assert tex.image.packed_file and hashlib.sha256(tex.image.packed_file.data).hexdigest()==spec['sha256']
        assert tex.inputs[0].links[0].from_node==tree.nodes['Study 02 • Offset']
        assert tree.nodes['Emission'].inputs[0].links[0].from_node==tex
        found['main_'+k]=(tree,spec,lower['keys'],k)
    assert len(found)==7 and sum(caps.values())==7
    return found,caps

def buttons():
    ob=scene.objects[study['changes']['left_row']['name']]
    mesh=ob.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges)
    assert len(bm.verts)==492 and all(f.calc_area()>1.e-11 for f in bm.faces)
    bm.free()
    ids=set(v for f in mesh.polygons if f.material_index==6 for v in f.vertices)
    ns={i:set() for i in ids}
    for e in mesh.edges:
        i,j=e.vertices
        if i in ns and j in ns:
            ns[i].add(j);ns[j].add(i)
    roots=scene.objects['TJ • Root'].matrix_world.inverted()
    m=roots@ob.matrix_world
    groups=[]
    while ids:
        wave={ids.pop()};part=set(wave)
        while wave:
            wave=set().union(*(ns[x]for x in wave))&ids
            part.update(wave);ids-=wave
        pts=[m@mesh.vertices[j].co for j in part]
        centre=sum(pts,Vector())/len(part)
        if .101<centre.y<.194:groups.append((round(centre.y,6),min(v.y for v in pts),max(v.y for v in pts),part))
    groups.sort()
    assert len(groups)==5 and all(len(g[-1])==16 for g in groups),[g[:3] for g in groups]
    edges=[b[1]-a[2]for a,b in zip(groups,groups[1:])]
    assert min(edges)>0
    touch=[]
    def tree(obj,selection=None):
        mesh=obj.data
        return BVHTree.FromPolygons([obj.matrix_world@v.co for v in mesh.vertices],
            [tuple(f.vertices)for f in mesh.polygons if selection is None or set(f.vertices)<=selection])
    caps=tree(ob,set.union(*(g[-1] for g in groups)))
    neighbor=[]
    for obj in scene.objects:
        if obj==ob or obj.type!='MESH' or not obj.name.startswith('SM_TJ_In_') or obj.hide_render:continue
        neighbor.append(obj.name)
        if caps.overlap(tree(obj)):touch.append(obj.name)
    return dict(caps=[v[0]for v in groups],narrowest_gap=min(edges),
                neighbor_meshes=len(neighbor),face_intersections=touch)

targets,faces=trees()
keys=buttons()
print('CAPS',keys)
seen={k:set()for k in targets}
errors=[]
poses={}
delta=0.
extra=[657,517,373,1,445,349,289,1]
for f in list(range(1,674))+extra:
    scene.frame_set(f)
    ix=bisect_right(times,f)-1
    indices={}
    for name,(tree,spec,data,k) in targets.items():
        if name.startswith('upper_'):
            w,h=spec['shape']
            sx,sy,_=tree.nodes['Footprint'].inputs[1].default_value
            dx,dy,_=tree.nodes['Selected sample'].inputs[1].default_value
            page=spec['columns']
        else:
            w,h=spec['extent']
            sx,sy,_=tree.nodes['Study 02 • Frame size'].inputs[1].default_value
            dx,dy,_=tree.nodes['Study 02 • Offset'].inputs[1].default_value
            page=spec['grid'][0]
        m,n=spec['margin'],spec['tile']
        stride=2*m+n
        tile=spec['drawings'].index(data[ix if k in ('left','centre','right') else 0]['tiles'][k])
        a,b=tile%page,tile//page
        residual=max(abs(sx*w-n),abs(sy*h-n),abs(dx*w-a*stride-m),abs((1-dy)*h-b*stride-m-n))
        if residual>.001:errors.append([f,name,tile,residual])
        delta=max(delta,residual)
        seen[name].add(tile)
        indices[name]=tile
    if f in poses:assert poses[f]==indices
    poses[f]=indices
assert not errors and sha(file)==study['sha256'] and scene.frame_current==1
assert all(len(v)==len(targets[k][1]['drawings']) for k,v in seen.items())
result=dict(source=study['sha256'],script=sha(__file__),checked=len(poses),sample_count=len(times),
            shuffled=extra,meshes=faces,caps=keys,drawings={k:len(v)for k,v in seen.items()},
            max_error_in_pixels=delta,mismatches=errors,
            selections={f:poses[f]for f in [1,169,251,289,316,349,373,397,421,445,517,556,589,657,673]},
            limit='Precomputed tile selection and five cap surface tests against nearby base meshes. Hidden housings, actual instruments and real-time behaviour remain outside the check.')
print('DISPLAY',result['drawings'],delta)
with file.with_name('display-check.json').open('x') as out:json.dump(result,out,indent=1);out.write('\n')
