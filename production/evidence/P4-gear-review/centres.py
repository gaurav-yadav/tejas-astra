"""Record positions in the saved scene without changing any object or light."""
from pathlib import Path
import bpy, hashlib, json
src=Path(bpy.data.filepath)
scene=bpy.context.scene
root=scene.objects['TJ • Root']
assert src.name in ('Tejas-P4-r08.blend','Tejas-P4-r09.blend') and bpy.app.background
out=src.parent/'evidence/P4-r09'/('centres-'+src.stem[-3:]+'.json')
assert not out.exists()
sha=hashlib.sha256(src.read_bytes()).hexdigest()
assert json.loads((src.parent/'evidence'/src.stem[6:]/'study.json').read_text())['sha256']==sha
controls=['FrontWheel_L','FrontWheel_R','MainWheel_L','MainWheel_R']
def ctrl(n):return scene.objects['CTRL_TJ_'+n]
data={'source':src.name,'sha256':sha,'coordinates':'Art coordinates in aircraft space. X toward nose, Z up. Control centres can be hidden behind the skin. No real-world travel implied.','parents':{},'centres':{}}
for p in ['MainDoor','MainLeaf','FrontDoor','FrontLeaf']:
    for side in ['_L','_R']:
        o=ctrl(p+side)
        data['parents'][p+side]=o.parent.name
for f in [1]+list(range(241,338))+[469,493,517,541,565]:
    scene.frame_set(f)
    inv=root.matrix_world.inverted()
    data['centres'][f]={n:[round(x,6) for x in (inv@ctrl(n).matrix_world).translation]for n in controls}
    if f in (1,241,289,337):print(src.stem,f,data['centres'][f])
out.write_text(json.dumps(data,indent=1)+'\n')

