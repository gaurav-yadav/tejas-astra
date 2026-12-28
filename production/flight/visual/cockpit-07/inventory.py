"""Inventory source collection membership, material risks and reversible LOD costs."""
import sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import bpy, out, protect, sha, source
import distant, material_check

scene=bpy.context.scene
rows={}
for obj in scene.objects:
    rows[obj.name]=dict(parent=obj.parent.name if obj.parent else None,
        groups=[c.name for c in obj.users_collection],type=obj.type,
        linked=[c.target.name for c in obj.constraints if getattr(c,'target',None)],
        action=obj.animation_data.action.name if obj.animation_data and obj.animation_data.action else None)
(out/'objects.json').write_text(json.dumps(rows,indent=1))
report=material_check.audit()
(out/'materials.json').write_text(json.dumps(report,indent=1))
with distant.trial() as trial:
    pass
(out/'distance.json').write_text(json.dumps(trial,indent=2)+'\n')
protect()
print('Inventory',len(rows),'objects,',len(report['materials']),'materials',flush=True)
