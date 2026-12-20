"""Disposable inspection. Test the handhold response. Does not save a scene."""
from pathlib import Path
import bpy, json, runpy, sys
tag,quality,light,view=sys.argv[sys.argv.index('--')+1:]
assert bpy.app.background and view=='grip' and tag.startswith('grip-alt-')
root=Path.cwd()
mat=bpy.data.materials['M_TJ_Study_Bakelite']
tree=mat.node_tree
sockets=tree.nodes['Map Range'].inputs
old=[sockets[i].default_value for i in (3,4)]
assert max(abs(a-b)for a,b in zip(old,[.502,.827]))<1.e-5
value=1
if tag.startswith('grip-alt-1'):
    sockets[3].default_value,sockets[4].default_value=.33,.565
elif tag.startswith('grip-alt-2'):
    value=1.8
    for point in tree.nodes['Color Ramp'].color_ramp.elements:
        point.color=(*(v*value for v in point.color[:3]),1.)
else:
    raise ValueError('Unknown variant')
users=[o.name for o in bpy.data.objects if any(s.material==mat for s in o.material_slots)]
print('Handhold users',users,flush=True)
runpy.run_path(str(root/'production/flight/visual/capture.py'),run_name='__main__')
folder=root/'.research/mac-visual-r01/frames'/tag/'v01'
report=folder/(light+'-grip.json')
batch=json.loads(report.read_text())
batch['temporary_grip_trial']=dict(material=mat.name,users=users,
    pigment_multiplier=value,roughness_before=old,roughness_after=[sockets[i].default_value for i in (3,4)])
report.write_text(json.dumps(batch,indent=2)+'\n')
