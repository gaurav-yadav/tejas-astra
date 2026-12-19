"""Display surface study on the selected visual 20. Reuse every face,
test value, UV and step key. Replace the small static keypad drawing.
"""
from pathlib import Path
import bpy,hashlib
import coating

PARENT='ddfd7fc205baab843ef863a6bfb5c7c6da3eabaefebbbfe12542622c45ac5a18'
SCOPE=('A restrained reflection on the three main screens, with a larger, clearer TEST DATA card in the keypad. '
       'All display data remains synthetic and all existing actions are retained.')
IMAGE='TJ • V21 • Menu test'
PRIOR='UPPER TEST • key'
KEY='M_TJ_Study15_key'
MIX='mid'
def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r20' and s.frame_current==1
    faces=coating.apply(MIX)
    src=Path(__file__).with_name('menu.png')
    sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    assert sha(src)=='91ad046b472a973fd9e233062b4878957f53e7ac92b5e3f534b743e5a8bc22cc'
    m=bpy.data.materials[KEY]
    n=m.node_tree.nodes
    card=n['Synthetic card']
    p=n['Principled BSDF']
    assert m.users==1 and not m.node_tree.animation_data
    assert p.inputs['Emission Color'].links[0].from_node==card
    old=card.image
    assert old.name==PRIOR and old.users==1
    previous=hashlib.sha256(old.packed_file.data).hexdigest()
    assert previous=='66cc73458130ca5525a3a93e2c9fb9aecd5e2be89936438b618a60e91adebbb1'
    new=bpy.data.images.load(str(src),check_existing=False)
    assert tuple(new.size)==tuple(old.size)==(268,268) and new.colorspace_settings.name=='sRGB'
    new.name=IMAGE
    new.pack()
    new.filepath='//study/menu21.png'
    for item in new.packed_files:item.filepath=new.filepath
    assert sha(src)==hashlib.sha256(new.packed_file.data).hexdigest()
    card.image=new
    assert not old.users
    bpy.data.images.remove(old)
    level=p.inputs['Emission Strength']
    assert abs(level.default_value-.55)<1.e-6
    level.default_value=.685
    return dict(faces=faces,mode=MIX,original_card=previous,menu=sha(src),drawing=sha(src.with_suffix('.js')),
        level=level.default_value,previous=.55,previous_glass=coating.CHOICES['old'],
        scope='The four ON labels are static test artwork. No switch behaviour, extra menus, avionics or real data.')
def validate(old,new):
    result={}
    for k,before in old.items():
        after=new[k]
        if k in ('timeline','eyes','lighting'):
            assert before==after
            continue
        edited=sorted(n for n in before.keys()&after.keys()if before[n]!=after[n])
        added=sorted(after.keys()-before.keys())
        removed=sorted(before.keys()-after.keys())
        assert edited==(sorted('SM_TJ_In_Display_'+x for x in ['left','centre','right']) if k=='slots'else []),(k,edited)
        assert added==([IMAGE] if k=='packed'else []),(k,added)
        assert removed==([PRIOR] if k=='packed'else []),(k,removed)
        result[k]=dict(changed=edited,new=added,removed=removed)
    return result
