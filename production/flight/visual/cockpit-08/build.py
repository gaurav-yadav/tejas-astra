"""Apply the C08 controls to a disposable, verified Phase 7 copy in background Blender.

All geometry is rebuilt from the new station definitions. The exterior, other
cockpit meshes, parent objects, authored poses and approved front panel stay in
the existing aircraft. This command never overwrites a source or a candidate.
"""
from pathlib import Path
import hashlib
import json
import sys
from math import radians

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE),str(HERE.parent/'cockpit-07')]
import assemble
import forms
import seat_adapter

MATERIAL = 'C08 • Flight deck controls'
UV = 'UV_C08'
TITLE = 'V81 • Cockpit controls'


def require(value,detail):
    if not value:
        raise ValueError(detail)


def scratch(path):
    dest=Path(path).absolute()
    require(dest==dest.resolve() and dest.is_relative_to(ROOT/'.research'), 'Use a local .research folder')
    return dest


def load_maps(folder,layout):
    maps={}
    for key,digest in layout['files'].items():
        require(key in ('tj_c08_controls','tj_c08_rm','tj_c08_light','tj_c08_height'),key)
        path=scratch(folder/(key+'.png'))
        raw=path.read_bytes()
        require(hashlib.sha256(raw).hexdigest()==digest and not bpy.data.images.get(path.name),key)
        image=bpy.data.images.load(str(path),check_existing=False)
        require(tuple(image.size)==(layout['size'],)*2,'Unexpected atlas dimensions')
        image.colorspace_settings.name='sRGB' if key=='tj_c08_controls' else 'Non-Color'
        image.filepath_raw='//Textures/'+path.name
        image.pack(data=raw,data_len=len(raw))
        require(image.packed_file and image.packed_file.data==raw,'Unpacked image '+key)
        maps[key]=image
    return maps


def shader(images):
    require(MATERIAL not in bpy.data.materials, 'C08 material already present')
    mat=bpy.data.materials.new(MATERIAL)
    mat.diffuse_color=(.048,.06,.069,1.)
    if mat.node_tree is None:
        mat.use_nodes=True
    nodes=mat.node_tree.nodes
    wire=mat.node_tree.links.new
    core=nodes['Principled BSDF']
    core.location=(680,230)
    nodes['Material Output'].location=(1020,230)
    def node(kind,label,x,y):
        item=nodes.new('ShaderNode'+kind)
        item.location=(x,y)
        item.label=label
        item.name=label
        return item
    uv=node('UVMap','Control atlas',-1080,115)
    uv.uv_map=UV
    def texture(key,label,y):
        tex=node('TexImage',label,-780,y)
        tex.image=images['tj_c08_'+key]
        tex.extension='EXTEND'
        tex.interpolation='Linear'
        wire(uv.outputs['UV'],tex.inputs['Vector'])
        return tex
    colour=texture('controls','Colour and legends',635)
    finish=texture('rm','Green roughness / blue metal',310)
    emission=texture('light','Legend aperture',-5)
    height=texture('height','Mould texture and abrasion',-350)
    wire(colour.outputs['Color'],core.inputs['Base Color'])
    separate=node('SeparateColor','Coating channels',-380,310)
    wire(finish.outputs['Color'],separate.inputs['Color'])
    wire(separate.outputs['Green'],core.inputs['Roughness'])
    wire(separate.outputs['Blue'],core.inputs['Metallic'])
    # The existing H01 lightplate control also dims the C08 legends.
    group=node('Group','H01 dimming',-372,-146)
    group.node_tree=bpy.data.node_groups['H01 • Cockpit illumination']
    intensity=node('Math','Illuminated marks only',-36,-35)
    intensity.operation='MULTIPLY'
    wire(emission.outputs['Color'],intensity.inputs[0])
    wire(group.outputs['Lightplate'],intensity.inputs[1])
    core.inputs['Emission Color'].default_value=(.295,.932,.603,1.)
    wire(intensity.outputs[0],core.inputs['Emission Strength'])
    bump=node('Bump','Fine surface relief',230,-270)
    bump.inputs['Strength'].default_value=.37
    bump.inputs['Distance'].default_value=.000075
    wire(height.outputs['Color'],bump.inputs['Height'])
    wire(bump.outputs['Normal'],core.inputs['Normal'])
    for item in nodes:
        item.select=False
    colour.select=True
    nodes.active=colour
    return mat


def install(obj,shape,material,tiles,size):
    """Keep the rig's original origin, parent, basis and instance name."""
    root=bpy.context.scene.objects['TJ • Root']
    require(obj.parent==root and obj.type=='MESH' and obj.data.users==1, obj.name)
    require(not obj.animation_data and obj.data.shape_keys is None, 'Unexpected animation on '+obj.name)
    require(all(m.type in ('BEVEL','WEIGHTED_NORMAL') for m in obj.modifiers), 'Unexpected modifier')
    to_local=obj.matrix_world.inverted() @ root.matrix_world
    vertices=[to_local @ (Vector(v)*.001) for v in shape.vertices]
    mesh=bpy.data.meshes.new('C08 • '+shape.name)
    mesh.from_pydata(vertices,[],shape.faces)
    mesh.update(calc_edges=True)
    require(not mesh.validate(verbose=True), 'Invalid loft '+obj.name)
    require(len(mesh.polygons)==len(shape.faces), 'Face order changed')
    mesh.polygons.foreach_set('use_smooth',shape.smooth)
    mesh.set_sharp_from_angle(angle=radians(54))
    layer=mesh.uv_layers.new(name=UV)
    coords=[]
    for uv,key in zip(shape.uvs,shape.patches,strict=True):
        x,y,w,h=tiles[key]
        for u,v in uv:
            coords.extend(((x+.5+u*(w-1))/size,1-(y+.5+(1-v)*(h-1))/size))
    require(len(coords)==2*len(mesh.loops),'UV length mismatch')
    layer.data.foreach_set('uv',coords)
    layer.active_render=True
    mesh.materials.append(material)
    old=obj.data
    obj.modifiers.clear()
    obj.data=mesh
    obj.material_slots[0].link='DATA'
    mesh.materials[0]=material
    require(obj.active_material==material and len(obj.material_slots)==1, 'Binding error '+shape.name)
    require(not old.users, 'Original mesh was shared')
    bpy.data.meshes.remove(old)
    obj['C08 surface']='Power grip' if shape.name=='PowerGrip' else 'Fixed dressing'
    mesh.update()


def run():
    require(bpy.app.background,'Use an isolated Blender process')
    src=scratch(bpy.data.filepath)
    folder,out=map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(out.suffix=='.blend' and not out.exists() and out.parent.is_dir(),'Choose a new scratch filename')
    assemble.inputs()
    saved=assemble.check_saved(assemble.OUTPUT)
    require(not src.samefile(assemble.OUTPUT/assemble.AIRCRAFT) and
            assemble.checksum(src)==saved['aircraft'],'Need a verified Phase 7 copy')
    scene=bpy.context.scene
    require(scene.frame_current==1 and len(scene.objects)==775 and not bpy.data.libraries,'Unexpected source scene')
    seat_adapter.check(scene)
    layout=json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    tiles={(k,m):(x,y,w,h) for k,m,x,y,w,h in layout['tiles']}
    kit=forms.controls()
    require(set(tiles)==kit.tiles(),'Regenerate the matching artwork')
    mat=shader(load_maps(folder,layout))
    for key,shape in kit.parts.items():
        install(scene.objects[forms.PREFIX+key],shape,mat,tiles,layout['size'])
    scene['C08 revision']='V81'
    scene['C08 parent']=saved['aircraft']
    scene['C08 appearance']=saved['approval']
    text=bpy.data.texts.new(TITLE)
    text.write('TEJAS MK1    /    V81    /    C08\n\n'
               'This whole aircraft carries the selected Phase 7 front panel and C08 side controls.\n'
               'Frame 1 is parked. Use the seated camera, then look down for the controls.\n'
               'The separate PowerGrip retains the Studio preview motion. AftBank_L is fixed.\n'
               'The rounded footwell faces and example legends are visual estimates.\n'
               'The new controls share the H01 Lightplate channel. Four C08 maps are packed.\n'
               'See production/evidence/cockpit-08/README.md for the matched renders.\n'
               'The Windows R3 game package is a separate build.\n')
    bpy.context.view_layer.update()
    seat_adapter.check(scene)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(out),copy=True,compress=True,
                                       relative_remap=False)=={'FINISHED'},'Save failed')
    require(assemble.checksum(src)==saved['aircraft'], 'Input was modified')
    print('C08 BUILT',out.name,out.stat().st_size,assemble.checksum(out),flush=True)


if __name__=='__main__':
    run()
