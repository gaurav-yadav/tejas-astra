"""Branch the saved first study. Scope its clear-glass treatment to the seated viewpoint.

Blender review shader only. The accepted studio look applies outside the cockpit.
There is no camera-name test, per-shot material swap, driver or runtime dependency.
"""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


base = Path.cwd()
source = Path(bpy.data.filepath)
assert bpy.app.background and source.parent == base / 'production/evidence/mac-cockpit-r01'
record = json.loads((source.parent / 'study.json').read_text())
assert source.name == record['file'] and digest(source) == record['sha256']
assert record['sha256'] == '3d84e7415f723ed51dcf47c36b3393abcf43bdb6160a81250b3bc57762cfbe7e'
master = base / record['source']
assert digest(master) == record['source_sha256']
out = source.parent.parent / 'mac-cockpit-r02'
out.mkdir(exist_ok=True)
branch = out / 'Tejas-Mk1-cockpit-r02.blend'
assert not branch.exists() and not (out / 'study.json').exists()
scene = bpy.context.scene
assert scene.frame_current == 1 and scene['Mac study'] == source.parent.name
material = bpy.data.materials['M_TJ_Study_Optical']
eye = Vector(record['eye_root'])
for name in ('SM_TJ_Canopy', 'SM_TJ_Screen'):
    pane = scene.objects[name]
    assert material in [slot.material for slot in pane.material_slots]
    assert (pane.matrix_world.inverted() @ scene.camera.matrix_world.translation - eye).length < .0001

# r01 lightened every back face, including the far side through the outer pane.
# Transform the viewer origin into the local coordinates shared by the shut panes.
# Blend back to the parent's Fresnel response away from the provisional seated eye.
# As the shell rises it moves away from the eye, restoring its exterior appearance.
tree = material.node_tree
nodes = tree.nodes
camera = nodes.new('ShaderNodeVectorTransform')
camera.vector_type = 'POINT'
camera.convert_from = 'CAMERA'
camera.convert_to = 'OBJECT'
camera.inputs[0].default_value = (0, 0, 0)
camera.label = 'Viewer in pane space'
distance = nodes.new('ShaderNodeVectorMath')
distance.operation = 'DISTANCE'
distance.inputs[1].default_value = eye
distance.label = 'Distance to study eye'
falloff = nodes.new('ShaderNodeMapRange')
falloff.label = 'Seated view only'
falloff.clamp = True
falloff.interpolation_type = 'SMOOTHSTEP'
for name, value in [('From Min', .12), ('From Max', .30), ('To Min', 1), ('To Max', 0)]:
    falloff.inputs[name].default_value = value
mask = nodes.new('ShaderNodeMath')
mask.operation = 'MULTIPLY'
mask.label = 'Inward glass near seat'
tree.links.new(camera.outputs[0], distance.inputs[0])
tree.links.new(distance.outputs['Value'], falloff.inputs['Value'])
tree.links.new(falloff.outputs['Result'], mask.inputs[0])
tree.links.new(nodes['Geometry'].outputs['Backfacing'], mask.inputs[1])
tree.links.new(mask.outputs[0], nodes['Mix'].inputs[0])
for node, position in [(camera, (-1260, 1010)), (distance, (-1030, 1010)),
                       (falloff, (-800, 1010)), (nodes['Geometry'], (-790, 600)),
                       (mask, (-560, 995)), (nodes['Fresnel'], (-780, 100)),
                       (nodes['Map Range'], (-540, 440)), (nodes['Mix'], (-275, 960)),
                       (nodes['Transparent BSDF'], (-270, 550)), (nodes['Principled BSDF'], (-270, 330)),
                       (nodes['Mix Shader'], (95, 685)), (nodes['Material Output'], (340, 685))]:
    node.location = position

scene['Mac study'] = out.name
bpy.data.collections['11  |  Cockpit study · r01'].name = '11  |  Cockpit study · r02'
notes = bpy.data.texts['MAC • Seated review']
notes.from_string(notes.as_string().replace(source.parent.name, out.name).replace(
    'The inward glass has lower reflection.',
    'Near the study eye, the inward glass has lower reflection. Outside it uses the original studio response.'))
bpy.ops.wm.save_as_mainfile(filepath=str(branch), compress=True, relative_remap=False, copy=True)
assert digest(source) == record['sha256'] and digest(master) == record['source_sha256']
record.update(revision=out.name, direct_parent=str(source.relative_to(base)),
              direct_parent_sha256=record['sha256'], file=branch.name, sha256=digest(branch),
              glass='Same surfaces. Original Fresnel outside. Back-face reflection mix 0.065 near the eye, '
                    'fading to the parent response between 0.12 and 0.30 pane-local art units. Review only.')
record['capture_sizes'] = {'forward and panel': [1920, 1080], 'other eye views': [1440, 810],
                           'quarter': [1500, 784], 'other exterior': 'as listed in exterior_cameras'}
(out / 'study.json').write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n')
print('SAVED', branch, record['sha256'])
