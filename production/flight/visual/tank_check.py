"""Separate optional-tank UV check. No writes to the scene."""
from pathlib import Path
import bpy,sys,hashlib,json
sys.path.insert(0,str(Path(__file__).parent))
from surface_check import src,digest
import surface_check as coverage
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
tanks=sorted([o for o in bpy.context.scene.objects if o.name.startswith('SM_TJ_Tank') and o.type=='MESH'],key=lambda o:o.name)
assert len(tanks)>=6
print('optional set',[(o.name,o.get('Base sheet')) for o in tanks],flush=True)
source=Path(coverage.__file__).read_text()
test=source[source.index('def inspect('):source.index("if __name__")]
needle="o.get('Base sheet')=='Airframe'"
assert test.count(needle)==1
# Only change the object set. Use exactly the same raw-triangle test.
import numpy as np
from collections import Counter
from surface_check import stats,samples
exec(compile(test.replace(needle,'o in tanks'),coverage.__file__,'exec'))
probe=inspect('Base')
assert len(probe['objects'])==len(tanks)
bindings={}
for obj in tanks:
    mats=[slot.material for slot in obj.material_slots]
    bindings[obj.name]=dict(base=obj.get('Base sheet'),materials=[m.name for m in mats],images=sorted(set(n.image.name for m in mats for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)))
data=dict(revision=src.name,sha256=digest,script=sha(__file__),sampler=sha(coverage.__file__),
          method='Optional tank meshes in isolation. Same 4096 square pixel-centre diagnostic as the body. A UV layout check does not require the optional collection to be visible. Values are model-scale estimates.',
          assignments=bindings,probe=probe)
assert sha(src)==digest
with (src.parent/'tank-uv.json').open('x') as f:
    json.dump(data,f,indent=2,ensure_ascii=False)
    f.write('\n')
