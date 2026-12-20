"""Extend the selected nine-key study from its saved binary. Never run on r45."""
from pathlib import Path
import re,sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hardware import master,sha,parent_sha,scene,scratch,ev,prefix
import backlight

before=Path(bpy.data.filepath)
assert bpy.app.background and before.is_relative_to(scratch) and sha(master)==parent_sha
assert scene['Hardware study']=='H01 / A / keypad, bezel, panel, nozzle'
assert scene.objects.get(prefix+'Crowned keys A') and 'Lighting study' not in scene
assert (scene.frame_current,scene.frame_end)==(1,673)
tag,*parts=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch('[a-z][0-9]{1,3}|final',tag)
assert set(parts)<={'dials','displays','aux','optics'}
assert not {'aux','optics'}.intersection(parts) or 'displays' in parts
dest=ev if tag=='final' else scratch/tag
dest.mkdir(parents=True,exist_ok=True)
binary=dest/'Tejas-Mk1-hardware-h01.blend'
assert not binary.exists()
scene['Lighting study']='Full control head'
scene['Hardware source']=sha(before)
backlight.build()
if 'dials' in parts:
    import controls
    controls.build()
if 'displays' in parts:
    import displays
    displays.build()
if 'aux' in parts:
    import auxiliary
    auxiliary.build()
if 'optics' in parts:
    import optics
    optics.build()
if 'displays' in parts:
    # The earlier left-corner A/B studies are saved separately. Do not
    # duplicate that experimental geometry in the integrated review copy.
    for old in ('Legend keys and square pockets','Concentric side buttons','Slotted and socket heads'):
        ob=scene.objects[prefix+old]
        assert ob.hide_render and ob.hide_viewport
        mesh=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        if not mesh.users:bpy.data.meshes.remove(mesh)
bpy.data.collections[prefix+'01  /  Nine keys'].name=prefix+'01  /  Control head'
scene['Lighting study']='Full control head / '+', '.join(parts)
bpy.context.view_layer.update()
assert not bpy.data.libraries and len(bpy.data.actions)==32
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
bpy.ops.wm.save_as_mainfile(filepath=str(binary),compress=True,relative_remap=False)
print('Saved',sha(binary))
