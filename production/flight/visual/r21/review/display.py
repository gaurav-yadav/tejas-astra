"""Repeat the display tests from r15. Only the menu image, menu strength
and three display finishes differ. Use the original 13 and 15 drawings
and step indices for comparison, independently of the 21 renderer.
"""
import hashlib,json
from pathlib import Path
earlier=Path('production/evidence/mac-visual-r15')
module=Path('production/flight/visual/r15/review/check.py')
assert hashlib.sha256(module.read_bytes()).hexdigest()=='d14993f5a8005a2a3c75c182d9f7434cfe0091281fce2d789444248fbabd97be'
controls=json.loads((earlier/'study.json').read_text())
assert controls['changes']['emission']['key']==.55
controls['changes']['emission']['key']=.685
src=module.read_text()
for key in ('inputs.json','manifest.json'):
    src=src.replace("file.with_name('"+key+"')","(earlier/'"+key+"')")
src=src.replace("study['changes']", "controls['changes']").replace('here=Path(__file__).parent','here=module.parent')
validation="""
spec21=study['changes']
folder21=Path(__file__).resolve().parents[1]
assert manifest['maps']['key']['image']==spec21['original_card']
assert sha(folder21/'menu.png')==spec21['menu'] and sha(folder21/'menu.js')==spec21['drawing']
manifest['maps']['key']['image']=spec21['menu']
assert study['before']['timeline']==study['after']['timeline']
assert study['before']['eyes']==study['after']['eyes']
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
"""
src=src.replace("times=[j",validation+"\ntimes=[j")
src=src.replace('result=dict(source=', "assert not keys['face_intersections']\nresult=dict(original_test=sha(module),reference=sha(earlier/'study.json'),surface=spec21,source=")
exec(compile(src,str(module),'exec'))
