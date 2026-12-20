"""Isolated visual studies. In Blender background mode pass -- <folder> A|B <sections...>."""
from pathlib import Path
import re, sys, bpy, json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hardware import master,sha,parent_sha,ev,scratch,scene,prefix

assert bpy.app.background and Path(bpy.data.filepath)==master and sha(master)==parent_sha
assert scene['Mac study']=='mac-visual-r45' and (scene.frame_start,scene.frame_current,scene.frame_end)==(1,1,673)
tag,shape,*sections=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch('[a-z][0-9]{1,3}|final|alternate',tag) and shape in ('A','B')
assert sections and set(sections)<=set(('keypad','bezel','panel','nozzle'))
dest=ev if tag=='final' else scratch/tag
dest.mkdir(exist_ok=True,parents=True)
binary=dest/'Tejas-Mk1-hardware-h01.blend'
assert not binary.exists()
for part in sections:
    print('Applying',part,flush=True)
    __import__(part).build(shape=='B')
bpy.context.view_layer.update()
scene['Hardware study']='H01 / '+shape+' / '+', '.join(sections)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
assert len(bpy.data.actions)==32 and not bpy.data.libraries
bpy.ops.wm.save_as_mainfile(filepath=str(binary),compress=True,relative_remap=False)
print('Saved',sha(binary),binary)
