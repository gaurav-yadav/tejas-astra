"""Build or reopen a material-only study. Never save the input file."""
import bpy
import hashlib
import json
from pathlib import Path
import re
import sys
from array import array

base=Path.cwd()
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(base/'production/flight/visual/hardware-h01')]
from hardware import master, sha, prefix, edition
import finishes, cabin, backlight

expected='09a1efb917f54a9d3ef37ce353ba898576f469ca8cb1d5eb27523da11dc327dd'
source=Path(bpy.data.filepath).resolve()
scratch=base/'.research/phase6'
assert bpy.app.background and source.is_relative_to((base/'.research').resolve())
assert not source.samefile(master) and sha(master)==sha(source)==expected

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()

def column(items,prop,fmt,n):
    data=array(fmt,[0])*(len(items)*n)
    if data:items.foreach_get(prop,data)
    return hashlib.sha256(data).hexdigest()

def mesh(m):
    return [column(m.vertices,'co','f',3),column(m.edges,'vertices','i',2),
            column(m.loops,'vertex_index','i',1),column(m.polygons,'loop_start','i',1),
            column(m.polygons,'material_index','i',1),
            [(l.name,column(l.data,'uv','f',2)) for l in m.uv_layers]]

def curves(action):
    return sorted((fc.data_path,fc.array_index,
                   [(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation)
                    for k in fc.keyframe_points])
                  for layer in action.layers for strip in layer.strips
                  for bag in strip.channelbags for fc in bag.fcurves)

def name(d):
    return d.name if d else None

def snapshot():
    db=bpy.data
    sc=bpy.context.scene
    objects={o.name:[name(o.data),name(o.parent),o.type,o.hide_render,o.hide_viewport,
                     name(o.animation_data.action) if o.animation_data else None]
             for o in sc.objects}
    images={i.name:[i.colorspace_settings.name,
                    [hashlib.sha256(p.packed_file.data).hexdigest() for p in i.packed_files]]
            for i in db.images if i.type not in ('RENDER_RESULT','COMPOSITING')}
    poses={}
    start=sc.frame_current
    for frame in (1,220,425,673):
        sc.frame_set(frame)
        poses[frame]=digest({o.name:[round(v,5) for row in o.matrix_world for v in row] for o in sc.objects})
    sc.frame_set(start)
    return dict(objects=len(objects),hierarchy=digest(objects),poses=digest(poses),
                meshes=len(db.meshes),geometryUV=digest({m.name:mesh(m) for m in db.meshes}),
                actions=len(db.actions),keyframes=digest({a.name:curves(a) for a in db.actions}),
                packed=sum(bool(i[1]) for i in images.values()),imageData=digest(images),
                scene=[start,sc.frame_start,sc.frame_end,name(sc.camera),name(sc.world),sc.render.engine],
                wear=db.node_groups[edition].nodes['Condition'].outputs[0].default_value,
                illumination=[db.node_groups[backlight.controls].nodes[k].outputs[0].default_value
                              for k in backlight.channels])

def slots():
    return {o.name:[(s.link,name(s.material)) for s in o.material_slots] for o in bpy.context.scene.objects}

def graphs():
    data={}
    for m in bpy.data.materials:
        if not m.node_tree or not m.users:continue
        t=m.node_tree
        nodes=sorted((n.name,n.type,name(getattr(n,'image',None)),name(getattr(n,'node_tree',None)))
                     for n in t.nodes)
        links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)
                     for l in t.links)
        data[m.name]=digest([nodes,links])
    return data

def palette(materials):
    """Check colour values and shader operations as well as graph connectivity."""
    import daylight
    def value(sock):
        v=getattr(sock,'default_value',None)
        if isinstance(v,bpy.types.ID):return name(v)
        if v is None or isinstance(v,(str,float,int)):return v
        return list(v)
    def settings(n):
        attrs=('blend_type','operation','uv_map','attribute_name','use_clamp','data_type',
               'noise_dimensions','distribution','interpolation','extension')
        knobs={k:getattr(n,k) for k in attrs if hasattr(n,k)}
        knobs['inputs']=[(s.identifier,value(s)) for s in n.inputs if not s.is_linked]
        if n.type in ('VALUE','RGB'):knobs['outputs']=[value(s) for s in n.outputs]
        return knobs
    trees={m:bpy.data.materials[m].node_tree for m in materials}
    trees[daylight.controls]=bpy.data.node_groups[daylight.controls]
    data={}
    for key,t in trees.items():
        wires=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)
                     for l in t.links)
        data[key]=digest([{n.name:settings(n) for n in t.nodes},wires])
    return data

def compare(a,b):
    errors=[k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)]
    assert not errors,errors[:20]


def main():
    mode,tag,*options=sys.argv[sys.argv.index('--')+1:]
    assert not options or (mode=='build' and options in (['r5'],['r5y'],['r6'],['r6b']))
    revision=options[0] if options else 'r3'
    assert mode in ('build','verify') and re.fullmatch('[A-Za-z0-9_-]+',tag)
    assert scratch.resolve()==scratch
    dest=scratch/(tag+'.blend')
    report=scratch/(tag+'.json')

    before=snapshot()
    initial=slots()
    original=graphs()
    if mode=='build':
        assert not any(p.exists() or p.is_symlink() for p in (dest,report))
        finishes.apply('r2')
        cabin.apply()
        compare(before,snapshot())
        changed=slots()
        affected=[k for k in initial if initial[k]!=changed[k]]
        assert affected and all(k.startswith('SM_TJ_In_') for k in affected)
        shaders=graphs()
        updated=sorted(m for m in original if m in shaders and shaders[m]!=original[m])
        assert len(updated)==36 and all(m.startswith(prefix) for m in updated),updated
        users=sorted(o for o,lst in initial.items() if any(m in updated for _,m in lst))
        assert len(users)==34 and all(o.startswith((prefix,'SM_TJ_In_')) for o in users)
        assert len(affected)==113
        for o in affected:
            for old,new in zip(initial[o],changed[o],strict=True):
                if old!=new:
                    assert new[0]=='OBJECT' and new[1].startswith('C06 • ')
        copies=[m for m in shaders if m.startswith('C06 • ')]
        assert len(copies)==62
        audit=dict(source=expected,preserved=before,cabinObjects=len(affected),copies=len(copies),
                   h01=updated,h01Users=users,assignments=digest(changed),graphs=digest(shaders))
        if revision!='r3':
            import daylight, accents
            daylight.apply()
            accents.apply(revision=='r5')
            if revision in ('r6','r6b'):
                import wear
                wear.apply(revision=='r6b')
            compare(before,snapshot())
            assert digest(slots())==audit['assignments']
            final=graphs()
            altered=sorted(m for m in shaders if shaders[m]!=final[m])
            allowed={prefix+'Window key  /  '+k for k in daylight.pigments}
            allowed.update(prefix+k for k in ('Dark square insert','Grey key edging',
                                               'Milk-grey insert','Opaque split window'))
            allowed.update(('C06 • Study_BrickKey','M_TJ_V34_YellowRim','M_TJ_V27_RightSurround'))
            assert set(altered)==allowed and final.keys()==shaders.keys(),altered
            users=sorted(o for o,lst in changed.items() if any(m in altered for _,m in lst))
            assert all(o.startswith((prefix,'SM_TJ_In_')) for o in users),users
            audit.update(revision=revision,dayMaterials=altered,dayUsers=users,graphs=digest(final))
        assert bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False,
                                           copy=True)=={'FINISHED'}
        audit['study']=sha(dest)
        assert audit['study']!=expected
        report.write_text(json.dumps(audit,indent=2)+'\n')
    else:
        audit=json.loads(report.read_text())
        assert dest.resolve()==dest and audit['source']==expected and sha(dest)==audit['study']
        compare(audit['preserved'],before)
        if 'revision' in audit:
            import accents, daylight
            assert audit['revision'] in ('r5','r5y','r6','r6b')
            finishes.apply('r2')
            cabin.apply()
            daylight.apply()
            accents.apply(audit['revision']=='r5')
            if audit['revision'] in ('r6','r6b'):
                import wear
                wear.apply(audit['revision']=='r6b')
            expected_palette=palette(audit['dayMaterials'])
            assert digest(slots())==audit['assignments'] and digest(graphs())==audit['graphs']
        bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
        assert Path(bpy.data.filepath).samefile(dest)
        compare(before,snapshot())
        assert digest(slots())==audit['assignments'],'material slots'
        assert digest(graphs())==audit['graphs'],'shader nodes'
        if 'revision' in audit:
            import daylight
            compare(expected_palette,palette(audit['dayMaterials']))
            print('Rebuilt palette',digest(expected_palette),flush=True)
            control=bpy.data.node_groups[daylight.controls].nodes['Day'].outputs[0]
            assert control.default_value==1
            for value in (False,True):
                daylight.daylight(value)
                assert control.default_value==float(value)
        for preset in ('off','low','lit'):
            backlight.set_look(preset)
            nodes=bpy.data.node_groups[backlight.controls].nodes
            assert all(abs(nodes[k].outputs[0].default_value-v)<1e-5
                       for k,v in zip(backlight.channels,backlight.looks[preset]))
        assert sha(dest)==audit['study']
    assert sha(master)==sha(source)==expected
    print(mode,tag,before,flush=True)


if __name__=="__main__":
    main()
