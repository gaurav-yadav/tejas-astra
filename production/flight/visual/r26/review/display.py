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
# Check the original four upper definitions and the replacement 21 menu.
earlier=file.parent.with_name('mac-visual-r15')
v21=file.parent.with_name('mac-visual-r21')
v26=file.parent.with_name('mac-visual-r26')
baseline=read(earlier/'study.json')['changes']
assert sha(earlier/'manifest.json')==baseline['manifest']
upper=read(earlier/'inputs.json')
manifest=read(earlier/'manifest.json')
main=read(base/'manifest.json')
lower=read(base/'inputs.json')
assert manifest['inputs']==sha(earlier/'inputs.json')
assert upper['baseline']==sha(base/'inputs.json')==main['inputs']
assert upper['samples']==lower['source']['samples.js']==sha(Path('production/flight/cockpit/instruments/samples.js'))
spec21=read(v21/'study.json')['changes']
folder21=here.parents[1]/'r21'
assert manifest['maps']['key']['image']==spec21['original_card']
assert sha(folder21/'menu.png')==spec21['menu'] and sha(folder21/'menu.js')==spec21['drawing']
manifest['maps']['key']['image']=spec21['menu']
baseline['emission']['key']=.685
# Substituting the right face must preserve a one-to-one map of the slots on
# the original sheet. Check both time-to-slot paths instead of assuming it.
spec26=read(v26/'study.json')['changes']
card=read(v26/'manifest.json')
sheet=card['maps']['right']
data=read(v26/'inputs.json')
assert sha(v26/'inputs.json')==card['inputs']
assert data['author']==card['author']==spec26['drawing']==sha(here/'art.js')
assert card['sampling']==sha(here/'render.mjs') and card['packing']==sha(here/'pack.py')
assert upper['baseline']==data['baseline'] and upper['samples']==data['samples']
assert sha(here.parent/'right.png')==spec26['image']==sheet['image']
previous=manifest['maps']['right']
assert previous['image']==spec26['previous']['image']
assert all(previous[n]==sheet[n]for n in ('columns','tile','step','shape','margin','frames'))
assert len(upper['keys'])==len(data['keys'])==235
assert len(previous['drawings'])==len(sheet['drawings'])==84
slots={}
for old,new in zip(upper['keys'],data['keys']):
    assert old['f']==new['f']
    idx=previous['drawings'].index(old['tiles']['right'])
    assert idx==sheet['drawings'].index(new['tiles']['right'])
    assert slots.setdefault(idx,new['values'])==new['values']
    old['tiles']['right']=new['tiles']['right']
assert len(slots)==len(set(map(tuple,slots.values())))==84
manifest['maps']['right']=sheet
baseline['emission']['right']=spec26['level']
assert study['before']['timeline']==study['after']['timeline']
assert study['before']['eyes']==study['after']['eyes']
assert study['after']['actions']==read(v21/'study.json')['after']['actions']
assert study['after']['packed']==read(v26/'study.json')['after']['packed']
for k in ['left','centre','right']:
    mat=scene.objects['SM_TJ_In_Display_'+k].material_slots[0].material
    assert mat.name=='M_TJ_V21_Display_'+k and mat.users==1
    nodes=mat.node_tree.nodes
    mix,em,coat=nodes['V06 · Glass share'],nodes['Emission'],nodes['Principled BSDF']
    assert nodes['Material Output'].inputs[0].links[0].from_node==mix
    assert mix.inputs[1].links[0].from_node==em and mix.inputs[2].links[0].from_node==coat
    params=[mix.inputs[0],em.inputs[1],coat.inputs['Roughness'],coat.inputs['Specular IOR Level']]
    assert all(not v.is_linked and abs(v.default_value-n)<1e-6 for v,n in zip(params,[.43,2.83,.153,.49]))
    assert all(abs(a-b)<1e-6 for a,b in zip(coat.inputs['Base Color'].default_value,(.003,.010,.015,1)))
times=[j['f']for j in lower['keys']]
assert times==[j['f']for j in upper['keys']]==main['samples']

def trees():
    found={}
    caps={}
    for name,record in baseline['mounts'].items():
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
        if k=='right':
            assert mat.name==spec26['material']
            assert all(abs(a-b)<1.e-6 for a,b in zip(p.inputs['Base Color'].default_value,spec26['ink']))
            assert tree.animation_data.action.name=='AN_TJ_Study15_right'
        tex=p.inputs['Emission Color'].links[0].from_node
        assert abs(p.inputs['Emission Strength'].default_value-baseline['emission'][k])<1.e-5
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
    ob=scene.objects[baseline['left_row']['name']]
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
assert not keys['face_intersections']
result=dict(upper_right=spec26,inputs=card['inputs'],atlas=sha(v26/'manifest.json'),
            main_glass=spec21,grid_unchanged=True,source=study['sha256'],script=sha(__file__),checked=len(poses),sample_count=len(times),
            shuffled=extra,meshes=faces,caps=keys,drawings={k:len(v)for k,v in seen.items()},
            max_error_in_pixels=delta,mismatches=errors,
            selections={f:poses[f]for f in [1,169,251,289,316,349,373,397,421,445,517,556,589,657,673]},
            limit='Precomputed tile selection and five cap surface tests against nearby base meshes. Hidden housings, actual instruments and real-time behaviour remain outside the check.')
print('DISPLAY',result['drawings'],delta)
with file.with_name('display-check.json').open('x') as out:json.dump(result,out,indent=1);out.write('\n')
