"""Apply the seat and centre control artwork to one disposable V81 copy."""
from collections import namedtuple
from hashlib import sha256
from pathlib import Path
from math import radians
import json
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import geometry
from build import require, scratch
import seat_adapter

MATERIAL = 'C09 • Seat and centre control'
UV = 'UV_C09'
TITLE = 'V82 • Seat and centre control'
COLOUR, SURFACE = 'tj_c09_seat','tj_c09_surface'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


# The upper seat uses the same colour / surface channels on its own UV set.
Finish = namedtuple('Finish','label name uv title colour surface size moving')
C09 = Finish('C09',MATERIAL,UV,TITLE,COLOUR,SURFACE,2048,geometry.MOVING)


def shader(folder,layout,finish=C09):
    require(set(layout['files'])=={finish.colour,finish.surface} and
            layout['size']==finish.size,'Wrong artwork for '+finish.label)
    require(finish.name not in bpy.data.materials and finish.title not in bpy.data.texts,'Already applied')
    mat = bpy.data.materials.new(finish.name)
    mat.diffuse_color = (.06,.064,.055,1.)
    if mat.node_tree is None:
        mat.use_nodes = True
    nodes,wire = mat.node_tree.nodes,mat.node_tree.links.new
    core = nodes['Principled BSDF']
    core.location = 520,240
    nodes['Material Output'].location = 857,240

    def node(kind,title,x,y):
        item = nodes.new('ShaderNode'+kind)
        item.name = item.label = title
        item.location = x,y
        return item

    uv = node('UVMap','Seat atlas',-1020,120)
    uv.uv_map = finish.uv

    def load(key,title,y):
        path = scratch(folder/(key+'.png'))
        raw = path.read_bytes()
        require(sha256(raw).hexdigest()==layout['files'][key] and path.name not in bpy.data.images,key)
        image = bpy.data.images.load(str(path),check_existing=False)
        require(tuple(image.size)==(layout['size'],)*2,'Unexpected texture size')
        image.colorspace_settings.name = 'sRGB' if key==finish.colour else 'Non-Color'
        image.filepath_raw = '//Textures/'+path.name
        image.pack(data=raw,data_len=len(raw))
        require(image.packed_file and image.packed_file.data==raw,'Texture packing failed')
        tex = node('TexImage',title,-740,y)
        tex.image = image
        tex.extension = 'EXTEND'
        wire(uv.outputs[0],tex.inputs['Vector'])
        return tex

    colour = load(finish.colour,'Yarn, moulding and metal',460)
    surface = load(finish.surface,'Height / roughness / metal',80)
    channels = node('SeparateColor','Finish channels',-370,87)
    relief = node('Bump','Grain and woven threads',100,-178)
    relief.inputs['Strength'].default_value = .51
    relief.inputs['Distance'].default_value = .00018
    wire(colour.outputs['Color'],core.inputs['Base Color'])
    wire(surface.outputs['Color'],channels.inputs[0])
    wire(channels.outputs['Red'],relief.inputs['Height'])
    wire(channels.outputs['Green'],core.inputs['Roughness'])
    wire(channels.outputs['Blue'],core.inputs['Metallic'])
    wire(relief.outputs[0],core.inputs['Normal'])
    for item in nodes:
        item.select = item==colour
    nodes.active = colour
    return mat


def fit(obj,shape,material,tiles,size,finish=C09):
    root = bpy.context.scene.objects['TJ • Root']
    require(obj.parent==root and obj.type=='MESH' and obj.data.users==1,obj.name)
    require(not obj.animation_data and not obj.data.shape_keys,'Unexpected rig change')
    require(all(m.type in ('BEVEL','WEIGHTED_NORMAL') for m in obj.modifiers),'Unexpected modifier')
    to_local = obj.matrix_world.inverted() @ root.matrix_world
    points = [to_local @ (Vector(v)*.001) for v in shape.vertices]
    mesh = bpy.data.meshes.new(finish.label+' • '+obj.name.removeprefix('SM_TJ_'))
    mesh.from_pydata(points,[],shape.faces)
    mesh.update(calc_edges=True)
    require(not mesh.validate(verbose=True) and len(mesh.polygons)==len(shape.faces),'Invalid mesh '+obj.name)
    mesh.set_sharp_from_angle(angle=radians(54))
    # Blender's sharp-from-angle call resets face smoothing. Restore the flat caps last.
    mesh.polygons.foreach_set('use_smooth',shape.smooth)
    layer = mesh.uv_layers.new(name=finish.uv)
    coords = []
    for uv,key in zip(shape.uvs,shape.patches,strict=True):
        x,y,w,h = tiles[key]
        for u,v in uv:
            coords.extend(((x+.5+u*(w-1))/size,1-(y+.5+(1-v)*(h-1))/size))
    require(len(coords)==2*len(mesh.loops),'Invalid UV count')
    layer.data.foreach_set('uv',coords)
    layer.active_render = True
    mesh.materials.append(material)
    old = obj.data
    previous = {slot.material for slot in obj.material_slots if slot.material}
    obj.modifiers.clear()
    obj.data = mesh
    obj.material_slots[0].link = 'DATA'
    mesh.materials[0] = material
    require(obj.active_material==material and len(obj.material_slots)==1, 'Binding error '+obj.name)
    require(not old.users,'Shared geometry')
    bpy.data.meshes.remove(old)
    for kept in previous:
        if not kept.users:
            kept.use_fake_user = True
    obj[finish.label+' surface'] = 'Moving grip' if obj.name in finish.moving else 'Fixed trim'
    mesh.update()


def run():
    require(bpy.app.background,'Use background Blender')
    src = scratch(bpy.data.filepath)
    folder,out = map(scratch,sys.argv[sys.argv.index('--')+1:])
    require(out.suffix=='.blend' and not out.exists() and out.parent.is_dir(),'Need a fresh scratch output')
    require(digest(geometry.INPUT)==digest(src)==geometry.V81 and not src.samefile(geometry.INPUT),
            'Expected a disposable copy of the released V81')
    scene = bpy.context.scene
    require(scene.frame_current==1 and len(scene.objects)==775 and not bpy.data.libraries
            and scene.get('C08 revision')=='V81','Unexpected source scene')
    seat_adapter.check(scene)
    kit = geometry.shapes(geometry.seed(scene))
    layout = json.loads(scratch(folder/'layout.json').read_text(encoding='utf8'))
    tiles = {(k,m):(x,y,w,h) for k,m,x,y,w,h in layout['tiles']}
    require(len(layout['tiles'])==len(tiles) and set(tiles)==kit.tiles(),'Mismatched swatches')
    material = shader(folder,layout)
    for name,shape in kit.parts.items():
        fit(scene.objects[name],shape,material,tiles,layout['size'])
    scene['C09 revision'] = 'V82'
    scene['C09 parent'] = geometry.V81
    text = bpy.data.texts.new(TITLE)
    text.write('TEJAS MK1    /    V82    /    C09\n\n'
               'This complete V81 successor carries the C08 controls and Phase 7 front panel.\n'
               'The seat pad, loose web ends, fittings, grip and side trim are visual estimates.\n'
               'Five centre-grip objects keep the existing Studio preview motion.\n'
               'C09 packs colour and surface. Surface red is relief, green roughness, blue metal.\n'
               'The image channels are Blender sources. See production/evidence/cockpit-09/README.md.\n'
               'The Windows R3 package is a separate build.\n')
    bpy.context.view_layer.update()
    seat_adapter.check(scene)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(out),copy=True,compress=True,
        relative_remap=False)=={'FINISHED'},'Save failed')
    require(digest(src)==geometry.V81,'Source modified')
    print('C09 BUILT',out.name,out.stat().st_size,digest(out),flush=True)


if __name__=='__main__':
    run()
