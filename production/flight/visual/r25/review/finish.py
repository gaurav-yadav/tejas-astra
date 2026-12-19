"""Reopen the two local finishes and the original shared colours on the rim.
This check has no scene writes. Run in a fresh Blender process with the
selected 25 file from the repository root and automatic execution off.
"""
from pathlib import Path
import hashlib,json,sys,bpy
from math import isclose
scope=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(scope))
import pass_art as art
assert Path(art.__file__).resolve()==scope/'pass_art.py'
path=Path(bpy.data.filepath)
out=path.parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
data=json.loads((out/'study.json').read_text())
assert sha(path)==data['sha256'] and data['direct_parent_sha256']==art.PARENT
def equal(a,b):
    if isinstance(a,list):
        assert len(a)==len(b)
        for v,w in zip(a,b):equal(v,w)
    elif isinstance(a,dict):
        assert a.keys()==b.keys()
        for k,v in a.items():equal(v,b[k])
    elif isinstance(a,str):assert a==b
    else:assert isclose(a,b,abs_tol=2e-6),(a,b)
s=bpy.context.scene
check={}
for name,expected in data['changes'].items():
    ob=s.objects[name]
    before=bpy.data.materials[expected['previous']['name']]
    selected=ob.active_material
    def users(mat):
        return sorted(o.name for o in s.objects if any(v.material==mat for v in o.material_slots))
    assert 'SM_TJ_Rim'in users(before)and users(selected)==[name]
    equal(art.state(before),expected['previous'])
    equal(art.state(selected),expected['selected'])
    ref,tint,metal,a,b=art.TINT[name[6:]]
    value=art.state(selected)
    equal(value['tint'],[art.linear(tint[i:i+2])for i in (0,2,4)]+[1.])
    equal(value['range'],[a,b])
    equal(value['metal'],metal)
    def topology(m):
        tree=m.node_tree
        return dict(nodes=sorted((n.name,n.bl_idname)for n in tree.nodes),
            wires=sorted((q.from_node.name,q.from_socket.identifier,q.to_node.name,q.to_socket.identifier)for q in tree.links))
    assert topology(before)==topology(selected)
    check[name]=dict(prior_objects=users(before),current_objects=users(selected),
        previous=art.state(before),local=art.state(selected),same_links=True)
assert len(check)==2
(out/'finish-check.json').write_text(json.dumps(dict(model=data['sha256'],script=sha(__file__),results=check),indent=1)+'\n')
print('COLLAR',list(check))
