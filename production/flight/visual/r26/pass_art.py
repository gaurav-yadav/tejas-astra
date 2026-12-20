"""Use a quieter upper-right synthetic test card on a copy of 25.
The existing sequence, face mappings and the other six cards remain intact.
"""
import bpy,hashlib
from pathlib import Path
PARENT='7d22c4781bc46eebf57d37c7fdef41d42b2f1f10d9169eec1a1f99ab4fad8ee0'
SCOPE='Upper right TEST face only. Dimmer background, fewer repeated readouts, larger figures and slim pointers at the same 235 sample times.'
OLD='UPPER TEST • right'
NEW='TJ • V26 • Upper right test'
PRIOR='50035280d4e6019c54d46be8090dd3a1847a515b7a745ac2a93074083db467c2'
CURRENT='23759a1abec1ed27f27a1338dc1d9c436e6aadbe83177174bdc80dd48a474250'
INK=(.004,.0125,.013,1)
STRENGTH=1.04
sha=lambda b:hashlib.sha256(b).hexdigest()
def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r25' and s.frame_current==1
    o=s.objects['SM_TJ_In_Standby_R']
    mat=o.material_slots[o.data.polygons[31].material_index].material
    assert mat.name=='M_TJ_Study15_right'and mat.users==1
    tree=mat.node_tree
    assert tree.animation_data.action.name=='AN_TJ_Study15_right'
    tile=tree.nodes['Synthetic card']
    p=tree.nodes['Principled BSDF']
    assert p.inputs['Emission Color'].links[0].from_node==tile
    old=tile.image
    assert old.users==1 and old.name==OLD and sha(old.packed_file.data)==PRIOR
    level=p.inputs['Emission Strength']
    base=p.inputs['Base Color']
    assert not (level.is_linked or base.is_linked) and abs(level.default_value-1.22)<1.e-6
    assert all(abs(x-y)<1.e-6 for x,y in zip(base.default_value,(.013,.031,.028,1)))
    before=dict(level=level.default_value,ink=list(base.default_value),image=PRIOR)
    src=Path(__file__).with_name('right.png')
    assert sha(src.read_bytes())==CURRENT
    new=bpy.data.images.load(str(src),check_existing=False)
    assert tuple(new.size)==tuple(old.size)==(1680,1512)
    assert new.colorspace_settings.name==old.colorspace_settings.name=='sRGB'
    new.name=NEW
    new.pack()
    new.filepath='//study/upper-right26.png'
    for item in new.packed_files:item.filepath=new.filepath
    assert sha(new.packed_file.data)==CURRENT
    tile.image=new
    assert old.users==0 and new.users==1
    bpy.data.images.remove(old)
    level.default_value=STRENGTH
    base.default_value=INK
    return dict(previous=before,level=level.default_value,ink=list(base.default_value),material=mat.name,
        image=CURRENT,drawing=sha((src.parent/'review/art.js').read_bytes()),
        limit='Synthetic test instrument for visual review only. The values and markings are illustrative.')
def validate(a,b):
    report={}
    for k,v in a.items():
        if k!='packed':assert v==b[k],k
        if not isinstance(v,dict):continue
        added=sorted(b[k].keys()-v.keys())
        removed=sorted(v.keys()-b[k].keys())
        assert added==([NEW]if k=='packed'else [])
        assert removed==([OLD]if k=='packed'else [])
        assert all(v[n]==b[k][n]for n in v.keys()&b[k].keys())
        report[k]=dict(new=added,removed=removed,changed=[])
    return report
