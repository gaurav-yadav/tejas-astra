"""Isolate the old painted return in temporary renders only. No scene saves."""
import bpy, hashlib, json, sys
from pathlib import Path
from bpy.app.handlers import persistent
assert bpy.app.background
here=Path(__file__).resolve()
root=Path.cwd()
sys.path.insert(0,str(root/'production/flight/motion'))
tag=sys.argv[sys.argv.index('--')+1]
assert tag in ['abase','anoghost','anoink']
mat,=[m for m in bpy.data.materials if m.node_tree and m.node_tree.nodes.get('V10 · Air brake return')]
print(mat.name)
tree=mat.node_tree
if tag!='abase':
    att=tree.nodes['V10 · Air brake return']
    for link in list(att.outputs['Fac'].links):
        if tag=='anoink' and 'relief' in link.to_node.name: continue
        s=link.to_socket
        tree.links.remove(link)
        s.default_value=1.
for ob in bpy.context.scene.objects:
    if ob.type=='MESH' and ob.data.attributes.get('TJ_BrakeOverlap'):
        print(ob.name,len(ob.data.vertices),ob.matrix_world.translation[:])
images=[]
@persistent
def start(scene,*unused):scene.render.use_persistent_data=False
@persistent
def finish(scene,*unused):images.append(Path(scene.render.filepath))
bpy.app.handlers.render_init.append(start)
bpy.app.handlers.render_post.append(finish)
import capture
for path in images:
    p=path.with_suffix('.json')
    d=json.loads(p.read_text())
    d.update(persistence=False,wrapper=capture.sha(here),test=tag)
    p.write_text(json.dumps(d,indent=1)+'\n')
