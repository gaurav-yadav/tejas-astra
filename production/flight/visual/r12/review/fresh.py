"""Re-render in a fresh Cycles session for every frame, in a disposable background process."""
import bpy
from bpy.app.handlers import persistent
from pathlib import Path
import sys, json, hashlib
here=Path(__file__).resolve()
lib=Path.cwd()/'production/flight/motion'
sys.path.insert(0,str(lib))
images=[]
@persistent
def start(scene,*unused):
    scene.render.use_persistent_data=False
@persistent
def finish(scene,*unused):
    assert not scene.render.use_persistent_data
    images.append(Path(scene.render.filepath))
bpy.app.handlers.render_init.append(start)
bpy.app.handlers.render_post.append(finish)
import capture
for path in images:
    sidecar=path.with_suffix('.json')
    item=json.loads(sidecar.read_text())
    assert item['image']==capture.sha(path)
    item.update(persistence=False,wrapper=hashlib.sha256(here.read_bytes()).hexdigest())
    sidecar.write_text(json.dumps(item,indent=1)+'\n')
print('FRESH',len(images))
