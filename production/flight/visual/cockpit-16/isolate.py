"""Produce a separate Mac/Windows pilot-art copy and verify it after reopening.

Start with Blender in background, factory startup and auto-execution disabled.
Only this process's disposable scene is trimmed. The aircraft stays read-only.
"""
from array import array
from hashlib import sha256
from pathlib import Path
import json
import sys

import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-07')]
import appearance_guard
import seat_adapter
import selection as spec
from selection import require,stamp,digest


def columns(rows,key,component,count):
    values=array(component,[0])*(len(rows)*count)
    rows.foreach_get(key,values)
    return sha256(values.tobytes()).hexdigest()


def mesh_shape(mesh):
    """Source polygons, corners, winding, coordinates, UVs and face material indices."""
    smooth=np.empty(len(mesh.polygons),dtype=np.bool_)
    mesh.polygons.foreach_get('use_smooth',smooth)
    return dict(vertices=len(mesh.vertices),faces=len(mesh.polygons),triangles=len(mesh.loop_triangles),
        smooth=sha256(smooth.tobytes()).hexdigest(),
        position=columns(mesh.vertices,'co','f',3),loops=columns(mesh.loops,'vertex_index','i',1),
        lengths=columns(mesh.polygons,'loop_total','i',1),
        slots=columns(mesh.polygons,'material_index','i',1),
        uv={uv.name:[uv.active,uv.active_render,columns(uv.uv,'vector','f',2)] for uv in mesh.uv_layers})


def binding(owner):
    track=owner.animation_data
    return track.action.name if track and track.action else None


def slots(objects):
    """Walk reachable texture nodes, including shared groups, before purging unrelated data."""
    visited=set()
    images={}
    animated={}
    def visit(tree):
        if not tree or tree.as_pointer() in visited:
            return
        visited.add(tree.as_pointer())
        for node in tree.nodes:
            if node.type=='GROUP':
                visit(node.node_tree)
            im=getattr(node,'image',None)
            if im is None or im.name in images:
                continue
            require(len(im.packed_files)==1,im.name)
            images[im.name]=dict(space=im.colorspace_settings.name,size=list(im.size),
                                sha256=sha256(im.packed_file.data).hexdigest())
    materials={slot.material for o in objects for slot in o.material_slots if slot.material}
    for mat in materials:
        tree=mat.node_tree
        visit(tree)
        for data,label in ((mat,'material'),(tree,'nodes')):
            if data and binding(data):
                animated[mat.name+'/'+label]=binding(data)
    require(len(materials)==143,'material count')
    return images,animated


def evaluated_shape(obj,graph,uvs,exact):
    """Preserve all source UVs exactly. Compare generated bevel corners separately."""
    evaluated=obj.evaluated_get(graph)
    try:
        mesh=evaluated.to_mesh(preserve_all_data_layers=True,depsgraph=graph)
        result=mesh_shape(mesh)
        result['corner_normals']=columns(mesh.corner_normals,'vector','f',3)
        if not exact and any(m.type=='BEVEL' for m in obj.modifiers):
            for uv in mesh.uv_layers:
                values=np.empty(len(uv.uv)*2,dtype='f')
                uv.uv.foreach_get('vector',values)
                uvs[obj.name,uv.name]=values
                result['uv'][uv.name][2]=len(values)
        return result
    finally:
        evaluated.to_mesh_clear()


def compare_bevels(a,b):
    """Blender may interpolate bevel UVs a float step apart on a second file open."""
    require(a.keys()==b.keys(),'evaluated UV groups')
    worst=0.
    for key,first in a.items():
        second=b[key]
        require(first.shape==second.shape and np.isfinite(first).all() and
                np.isfinite(second).all(),key)
        deviation=np.abs(first-second)
        step=np.spacing(np.maximum(1.,np.maximum(np.abs(first),np.abs(second))))
        require((deviation<=np.minimum(2*step,2e-6)).all(),('bevel UV change',key))
        worst=max(worst,float(deviation.max(initial=0.)))
    print('Compared',len(a),'bevel UV layers, maximum absolute difference',worst,flush=True)


def snapshot(scene,uvs):
    scene.frame_set(1)
    bpy.context.view_layer.update()
    names=spec.roster()
    require(set(names)<=set(scene.objects.keys()),'missing source objects')
    require(scene.camera and scene.camera.name==spec.CAMERA,'pilot camera')
    parts,atlas=spec.art()
    targets=[scene.objects[k] for k in names]
    graph=bpy.context.evaluated_depsgraph_get()
    layout={}
    for obj in targets:
        require(not (obj.hide_render or obj.hide_viewport or obj.hide_get() or obj.constraints)
                and obj.visible_get(),obj.name)
        item=layout[obj.name]=dict(type=obj.type,parent=obj.parent.name if obj.parent else None,
            action=binding(obj),data=obj.data.name if obj.data else None,
            inverse=[list(row) for row in obj.matrix_parent_inverse],
            slots=[s.material.name if s.material else None for s in obj.material_slots],
            modifiers=[[m.type,m.name,m.show_render,m.show_viewport] for m in obj.modifiers])
        if obj.type=='MESH':
            item['mesh']=mesh_shape(obj.data)
        if obj.name in parts:
            mesh=item['mesh']
            part=parts[obj.name]
            uv='UV_'+part['atlas']
            require((mesh['faces'],mesh['triangles'])==(part['faces'],part['triangles']) and
                    list(mesh['uv'])==[uv] and mesh['uv'][uv][:2]==[True,True] and
                    len(item['slots'])==1 and item['slots'][0].startswith(part['atlas']+' • '),
                    ('artwork mismatch',obj.name))
        if obj.type in ('MESH','CURVE'):
            item['evaluated']=evaluated_shape(obj,graph,uvs,obj.name in parts)
    moving=spec.hierarchy(layout)
    images,animated=slots(targets)
    require(all(images.get(k,{}).get('sha256')==v for k,v in atlas.items()),'atlas bytes')
    require(len(images)==36,('image count',len(images)))
    graph_data=appearance_guard.fingerprint(scene,set(scene.objects.keys()).difference(names))
    poses={}
    # Check the inherited timeline including all keyed canopy positions and
    # every half frame from closed to open.
    samples=sorted({1,97,145,220,241,289,337,373,425,469,517,565,577,601,625,657,673}
                   |{25+i/2 for i in range(97)})
    for frame in samples:
        scene.frame_set(int(frame),subframe=frame-int(frame))
        poses[f'{frame:g}']=stamp([[round(v,6) for row in o.matrix_world for v in row] for o in targets])
    scene.frame_set(1)
    return dict(members=names,types=spec.TYPES,moving_canopy=moving,layout=stamp(layout),
                evaluated_triangles=sum(x['evaluated']['triangles'] for x in layout.values()
                                        if 'evaluated' in x),
                materials=dict(count=sum(k.startswith('base/') for k in graph_data),sha256=stamp(graph_data)),
                bevel_uv_layers=len(uvs),bevel_uv_limit=2e-6,
                images=images,animated_materials=animated,bindings=seat_adapter.check(scene),
                poses=poses,station_meshes=len(parts),
                station_triangles=sum(p['triangles'] for p in parts.values()))


def reopen(path):
    require(bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)=={'FINISHED'}
            and Path(bpy.data.filepath)==path and not bpy.data.libraries
            and len(bpy.data.scenes)==1 and bpy.context.scene.frame_current==1,
            ('parked aircraft required',path))
    return bpy.context.scene


def unchanged(a,b,when):
    require(a==b,(when,[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]))


def trim(scene,before,uvs,dest):
    chosen=set(before['members'])
    require(len(scene.objects)==len(bpy.data.objects)==775 and set(spec.LEGACY)<=set(scene.objects.keys()),
            'expected full V85')
    require(all(scene.objects[k].hide_render and scene.objects[k].hide_viewport for k in spec.LEGACY),
            'removed keys must be inactive')
    require(not dest.exists() and not dest.is_symlink(),'new copy only')
    bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.name not in chosen])
    # A number of these objects still own inactive material pointers
    # left over from older meshes. Remove only materials outside every
    # selected slot, then compare the complete active graphs below.
    live={slot.material for o in scene.objects for slot in o.material_slots if slot.material}
    require(len(live)==143,'unrecognised slot set')
    bpy.data.batch_remove(ids=[m for m in bpy.data.materials if m not in live])
    for sheet in list(bpy.data.texts):
        bpy.data.texts.remove(sheet)
    # Drop fake users on unused assets in this unsaved copy. Keep the
    # source world and all reachable nodes. Keep existing parenting.
    for group in (bpy.data.materials,bpy.data.images,bpy.data.meshes,bpy.data.curves,
                  bpy.data.node_groups,bpy.data.actions,bpy.data.worlds):
        for item in group:
            if item.use_fake_user:
                item.use_fake_user=False
    for collection in list(bpy.data.collections):
        if not collection.all_objects:
            bpy.data.collections.remove(collection)
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    bpy.context.view_layer.update()
    intermediate={}
    unchanged(before,snapshot(scene,intermediate),'before save')
    compare_bevels(uvs,intermediate)
    scene['Pilot artwork']='V85 · separate pilot inspection · not a simulator package'
    require(bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,
            compress=True,copy=True)=={'FINISHED'},'pilot copy save failed')


def main():
    require(bpy.app.background and not bpy.data.filepath and
            {'--factory-startup','--disable-autoexec'}<=set(sys.argv)
            and not {'-y','--enable-autoexec'}.intersection(sys.argv),
            'start with an empty, isolated process')
    mode,folder=sys.argv[sys.argv.index('--')+1:]
    require(mode in ('build','verify'),mode)
    directory=spec.destination(folder)
    dest=directory/'Tejas-Pilot-V85.blend'
    log=directory/'isolation.json'
    require(digest(spec.SOURCE)==spec.V85,'V85 source')
    if mode=='build':
        require(not directory.exists(),'choose a fresh output directory')
        directory.mkdir(parents=True)
    else:
        require(log.resolve()==log and dest.resolve()==dest and dest.stat().st_nlink==1,
                'pilot file links')
    scene=reopen(spec.SOURCE)
    uvs={}
    before=snapshot(scene,uvs)
    print('SOURCE',len(before['members']),'objects',len(before['images']),'images',
          len(before['poses']),'poses',flush=True)
    if mode=='build':
        trim(scene,before,uvs,dest)
    stamp_before=digest(dest)
    scene=reopen(dest)
    require(sorted(bpy.data.objects.keys())==sorted(scene.objects.keys())==before['members'],
            'unintended objects or missing members')
    restored={}
    unchanged(before,snapshot(scene,restored),'reopened copy')
    compare_bevels(uvs,restored)
    retained={im.name for im in bpy.data.images if im.type not in ('RENDER_RESULT','COMPOSITING')}
    require(set(before['images'])==retained and all(bpy.data.images[k].packed_file for k in retained)
            and len(bpy.data.materials)==before['materials']['count'],
            ('unexpected images or materials',sorted(retained-set(before['images'])),len(bpy.data.materials)))
    stats=dict(source=spec.V85,study=stamp_before,bytes=dest.stat().st_size,
               blender=bpy.app.version_string,packed_images=len(retained),**before)
    require(digest(spec.SOURCE)==spec.V85 and digest(dest)==stamp_before,'input change')
    if mode=='build':
        with log.open('x',encoding='utf8') as f:
            json.dump(stats,f,indent=2,sort_keys=True,allow_nan=False)
            f.write('\n')
    else:
        unchanged(spec.record(log),stats,'receipt')
    print('VERIFIED',mode,dest.name,stats['bytes'],stats['study'],stats['packed_images'])


if __name__=='__main__':
    main()
