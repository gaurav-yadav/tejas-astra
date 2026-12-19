"""Repeat the same surface sample after bringing the optional tanks into the layer."""
from pathlib import Path
import bpy,sys,json
layer=bpy.context.view_layer
pair=layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
pair.exclude=False
layer.update()
names={o.name[6:] for o in pair.collection.all_objects if o.name.startswith('SM_TJ_') and not o.hide_render}
print('TANK SET',sorted(names))
assert names
sys.path.insert(0,str(Path(__file__).resolve().parent))
import probe as test
found=names.intersection(test.static)
print('IN REGION',sorted(found))
assert found and test.full
record=dict(test.result)
record.pop('measurements')
record.update(pair=sorted(names),inside=sorted(found),wrapper=test.sha(__file__))
(test.base/(test.label+'-selection.json')).write_text(json.dumps(record,indent=1)+'\n')
