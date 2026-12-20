"""Adjust specific finish controls on a full T01 trial, independently of the livery.
Run on a saved full trial, then check its saved child. See README.md.
"""
from pathlib import Path
import bpy, hashlib, json, re, sys

root=Path.cwd()
src=Path(bpy.data.filepath)
mode,name,*extra=sys.argv[sys.argv.index('--')+1:]
assert mode in ('apply','check') and bpy.app.background and src.is_relative_to(root)
assert re.fullmatch('[a-zA-Z0-9-]+',name)
source=root/'production/art/Tejas-Mk1/Finishes'/(name+'.json')
spec=json.loads(source.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
doc=json.loads((src.parent/'study.json').read_text())
assert doc['study']=='texture-t01' and doc['sha256']==sha(src)
assert spec['base']=='Full' and doc['amount']==1. and doc['scope']=='full'
assert bpy.context.scene['T01 livery']==doc['livery']['skin']
applying=mode=='apply'
if applying:
    assert 'treatment' not in doc
    tag,=extra
    assert re.fullmatch('[a-z][0-9]{1,2}',tag)
    dst=root/'.research/texture-t01'/tag
    assert not dst.exists()
else:
    assert not extra
    assert doc['treatment']['source']==sha(source) and doc['treatment']['script']==sha(Path(__file__))
    assert bpy.context.scene['T01 treatment']==spec['name']

def assign(socket,strength):
    assert 0.<=strength<=1.
    if applying:socket.default_value=strength
    assert abs(socket.default_value-strength)<1e-6

for short,strength in spec['layers'].items():
    key='T01 • '+short
    selected=[(n,m) for n,m in doc['materials'].items() if m['group']==key]
    assert selected,short
    for shader,m in selected:
        node=bpy.data.materials[shader].node_tree.nodes[key]
        if applying:m['amount']*=strength
        assign(node.inputs['Amount'],m['amount'])

# These controls set ink opacity, not the strength of the surrounding finish.
wing=bpy.data.node_groups['T01 • Wings satin']
for title,value in spec['printing'].items():
    mix,=[n for n in wing.nodes if n.label==title]
    scale=mix.inputs[0].links[0].from_node.inputs[1].links[0].from_node
    assert scale.operation=='MULTIPLY' and not scale.inputs[1].is_linked
    assign(scale.inputs[1],value)

if applying:
    bpy.context.scene['T01 treatment']=spec['name']
    dst.mkdir(parents=True)
    target=dst/doc['binary']
    result=bpy.ops.wm.save_as_mainfile(filepath=str(target),copy=True,compress=True,relative_remap=False,check_existing=False)
    assert result=={'FINISHED'} and sha(src)==doc['sha256']
    doc['treatment']=dict(name=spec['name'],file=source.name,source=sha(source),
                          previous=doc['sha256'],script=sha(Path(__file__)),printing=spec['printing'])
    doc['sha256']=sha(target)
    (dst/'study.json').write_text(json.dumps(doc,indent=1,ensure_ascii=False)+'\n')
print('T01',mode,name,doc['livery']['skin'],doc['sha256'])
