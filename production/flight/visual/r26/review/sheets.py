"""Read the two visible right-hand cards directly from the packed images.
Run on the saved 25 and 26. No external texture lookup or scene save.
"""
from pathlib import Path
import bpy,hashlib,json
model=Path(bpy.data.filepath)
base=model.parent.parent
target=base/'mac-visual-r26'
data=json.loads(model.with_name('study.json').read_text())
sha=lambda raw:hashlib.sha256(raw).hexdigest()
assert sha(model.read_bytes())==data['sha256']
n=int(data['revision'][-2:])
assert n in [25,26]
assert model.parent==base/f'mac-visual-r{n}'
s=bpy.context.scene
assert bpy.app.background and s.frame_current==1 and s['Mac study']==data['revision']
o=s.objects['SM_TJ_In_Standby_R']
upper=o.material_slots[o.data.polygons[31].material_index].material
lower=s.objects['SM_TJ_In_Display_right'].material_slots[0].material
u=upper.node_tree.nodes['Synthetic card'].image
v=lower.node_tree.nodes['Study 02 • Film'].image
dest=target/'cards'
dest.mkdir(exist_ok=True)
details={}
for face,img in [('upper',u),('main',v)]:
    b=img.packed_file.data
    h=sha(b)
    if face=='main':
        assert h==json.loads((base/'mac-visual-r13/manifest.json').read_text())['displays']['right']['sha256']
        path=dest/'main.png'
    elif n==25:
        assert h==json.loads((base/'mac-visual-r15/manifest.json').read_text())['maps']['right']['image']
        path=dest/'prior.png'
    else:
        assert h==json.loads((target/'manifest.json').read_text())['maps']['right']['image']
        path=Path(__file__).resolve().parent.parent/'right.png'
        assert path.exists()
    if not path.exists():path.write_bytes(b)
    assert sha(path.read_bytes())==h
    details[face]=dict(image=img.name,digest=h,shape=list(img.size),sheet=path.name)
assert sha(model.read_bytes())==data['sha256']
print(model.name,[(k,row['digest'][:10])for k,row in details.items()])
(dest/f'packed-{n}.json').write_text(json.dumps(dict(model=data['sha256'],script=sha(Path(__file__).read_bytes()),images=details),indent=1)+'\n')
