"""Build a separate pilot working copy in memory, then check it after reopening."""
import sys, json, re
import hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import bpy, out, expected, sha, apply, protect
import seat_adapter

keep={'TJ • Root','CTRL_TJ_Canopy','Review • Eye'}
groups=('03  |  Cockpit and canopy','11A ·','11B ·','11C ·','11D ·','11E ·','11F ·',
        'H01 • 01  /  Control head','H01 • 02  /  Display frame')
def selected():
    return {o.name for o in bpy.context.scene.objects if any(c.name.startswith(groups) for c in o.users_collection)}

def stamp(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()

def appearance(objects):
    images={}
    nodes={}
    def walk(tree):
        if not tree or tree.as_pointer() in seen:
            return
        seen.add(tree.as_pointer())
        for node in tree.nodes:
            if node.type=='GROUP':
                walk(node.node_tree)
            image=getattr(node,'image',None)
            if image and image.name not in images:
                assert image.packed_files,image.name
                images[image.name]=[image.colorspace_settings.name,
                    [hashlib.sha256(p.packed_file.data).hexdigest() for p in image.packed_files]]
    seen=set()
    materials={m.material for o in objects for m in o.material_slots if m.material}
    for m in materials:
        tree=m.node_tree
        nodes[m.name]=[len(tree.nodes),len(tree.links)] if tree else []
        walk(tree)
    assert 'H01 • key-moulds.png' in images
    return dict(materialCount=len(materials),materialGraphSizes=stamp(nodes),
                images=images)

def uv_state(mesh):
    from array import array
    layers={}
    for uv in mesh.uv_layers:
        buf=array('f',[0.0])*(2*len(uv.uv))
        uv.uv.foreach_get('vector',buf)
        layers[uv.name]=[uv.active,uv.active_render,hashlib.sha256(buf).hexdigest()]
    slots=array('i',[0])*len(mesh.polygons)
    mesh.polygons.foreach_get('material_index',slots)
    return [layers,hashlib.sha256(slots).hexdigest()]

def snapshot():
    scene=bpy.context.scene
    seat_adapter.check(scene)
    picked=selected()
    assert len(picked)==216
    all_names=sorted(picked|keep)
    objects=[scene.objects[k] for k in all_names]
    layout={}
    for o in objects:
        assert not o.parent or o.parent.name in all_names
        mesh=o.data if o.type=='MESH' else None
        layout[o.name]=[o.type,o.parent.name if o.parent else None,
                        o.animation_data.action.name if o.animation_data and o.animation_data.action else None,
                        [s.material.name if s.material else None for s in o.material_slots],
                        [len(mesh.vertices),len(mesh.polygons),uv_state(mesh)] if mesh else None]
    frames={}
    start=scene.frame_current
    action=scene.objects['CTRL_TJ_Canopy'].animation_data.action
    tests={1,241,673}
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    tests.update(round(k.co.x) for k in curve.keyframe_points)
    for frame in sorted(tests):
        scene.frame_set(frame)
        frames[str(frame)]=stamp({o.name:[round(x,6) for r in o.matrix_world for x in r] for o in objects})
    scene.frame_set(start)
    return dict(layout=stamp(layout),members=all_names,poses=frames,**appearance(objects))


def main():
    mode,tag,revision=sys.argv[sys.argv.index('--')+1:]
    assert mode in ('build','verify') and re.fullmatch('[a-zA-Z0-9-]+',tag)
    dest=out/(tag+'.blend')
    log=out/(tag+'.json')
    apply(revision)
    before=snapshot()
    if mode=='build':
        assert dest.resolve()==dest and log.resolve()==log
        assert all(not q.exists() and not q.is_symlink() for q in (dest,log))
        # Dispose of unrelated objects only in the isolated Blender process.
        keep_names=set(before['members'])
        bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.name not in keep_names])
        # Remove unrelated non-scene users only inside this disposable copy.
        for group in (bpy.data.materials,bpy.data.images,bpy.data.meshes):
            for item in group:
                if item.use_fake_user:item.use_fake_user=False
        bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
        bpy.context.view_layer.update()
        assert snapshot()==before
        assert bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,compress=True,copy=True)=={'FINISHED'}
        audit=dict(source=expected,revision=revision,study=sha(dest),bytes=dest.stat().st_size,**before)
        log.write_text(json.dumps(audit,indent=2)+'\n')
    else:
        assert log.resolve()==log
        audit=json.loads(log.read_text())
        assert audit['source']==expected and dest.resolve()==dest and audit['study']==sha(dest)
        assert audit['revision']==revision
        assert all(audit[k]==v for k,v in before.items())
        bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
        assert Path(bpy.data.filepath).samefile(dest)
        assert sorted(bpy.context.scene.objects.keys())==before['members']
        assert snapshot()==before
        assert sha(dest)==audit['study']
        print('Packed',sum(bool(x.packed_files) for x in bpy.data.images),'actions',len(bpy.data.actions))
    protect()
    print(mode,tag,len(before['members']),len(before['poses']),audit['bytes'])


if __name__=="__main__":
    main()
