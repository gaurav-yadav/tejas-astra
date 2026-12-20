"""Replace the synthetic centre test card alone. Keep the same image
name, timing, brightness, camera, grip and 41 slots. Blender art only.
"""
from pathlib import Path
import bpy,hashlib,json
PARENT='70737993fb7c7f59c9af10004d0e2c7efd6eef7a6bec8b5af59e2ea945d8b59c'
SCOPE='Improve low-eye visibility of the three synthetic leg-state words beside a larger compass. Retain the existing 235 test samples.'
PRIOR='0137054d359152113c47b507199914bbaa40b58e145b7c53837c09d70bd05704'
CURRENT='adc1cbbf8abf95af1e857c71a7612e138feeea73d9ff36ca7d29c98d5a1d4fd5'
KEY='TEST FLIGHT • centre'
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def apply():
    s=bpy.context.scene
    assert bpy.app.background and s['Mac study']=='mac-visual-r39'and s.frame_current==1
    display=s.objects['SM_TJ_In_Display_centre']
    mat=display.material_slots[0].material
    assert mat.name=='M_TJ_V21_Display_centre'and mat.users==1
    tree=mat.node_tree
    tile=tree.nodes['Study 02 • Film']
    prev=tile.image
    assert tree.nodes['Emission'].inputs[0].links[0].from_node==tile
    assert prev.name==KEY and prev.users==1 and sha(prev.packed_file.data)==PRIOR
    folder=Path(__file__).resolve().parent
    src=folder/'centre.png'
    assert sha(src.read_bytes())==CURRENT
    fresh=bpy.data.images.load(str(src),check_existing=False)
    assert tuple(fresh.size)==tuple(prev.size)==(2800,2400)
    assert fresh.colorspace_settings.name==prev.colorspace_settings.name=='sRGB'
    fresh.pack()
    fresh.filepath='//study/centre40.png'
    for f in fresh.packed_files:f.filepath=fresh.filepath
    assert sha(fresh.packed_file.data)==CURRENT
    tile.image=fresh
    assert prev.users==0 and fresh.users==1
    bpy.data.images.remove(prev)
    fresh.name=KEY
    return dict(previous=PRIOR,image=CURRENT,material=mat.name,name=KEY,variant='column',
                layout=sha((folder/'review/layout.js').read_bytes()),
                limit='One synthetic visual test face for a Blender camera comparison. No live input or aircraft display claim.')
def validate(a,b):
    report={}
    for k,v in a.items():
        if k!='packed':assert v==b[k],k
        if not isinstance(v,dict):continue
        assert v.keys()==b[k].keys()
        changed=sorted(n for n in v if v[n]!=b[k][n])
        assert changed==([KEY]if k=='packed'else [])
        report[k]=dict(new=[],removed=[],changed=changed)
    assert (a['packed'][KEY],b['packed'][KEY])==(PRIOR,CURRENT)
    return report
