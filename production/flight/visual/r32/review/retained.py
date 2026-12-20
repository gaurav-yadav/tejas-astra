"""Run the original motion tests with the two individually verified new
finish maps. The prior checks remain pinned to the reviewed source code.
Allow later studies only when their packed images and actions match 32.
"""
from pathlib import Path
import hashlib
base32=Path('production/flight/visual/r31/review/retained.py')
assert hashlib.sha256(base32.read_bytes()).hexdigest()=='65b586523e5c185d387fd251eb238414e199487f4a2920f0c8f8204d58113bac'
code32=base32.read_text()
first32=code32.index('selected31=load31')
last32=code32.index('ancestors31={}')
code32=code32[:first32]+"""work32=load31(Path(bpy.data.filepath))
selected31=work32
read31={im.name:digest31(im.packed_file.data) for im in bpy.data.images if im.packed_file}
assert len(read31)==48 and packed31(read31)==work32['after']['packed']
seq32=int(work32['revision'][-2:])
assert 32<=seq32<=39
for index32 in range(seq32,31,-1):
    assert work32['revision']=='mac-visual-r'+str(index32)
    parent32=load31(Path(work32['direct_parent']))
    assert parent32['revision']=='mac-visual-r'+str(index32-1)
    assert parent32['sha256']==work32['direct_parent_sha256']
    assert work32['before']==parent32['after']
    for part32 in ('actions','eyes','timeline'):
        assert work32['before'][part32]==work32['after'][part32]
    if index32>32:
        assert not work32['new_data_maps'] and work32['before']['packed']==work32['after']['packed']
    else:
        name32='TJ • V32 • Bow finish'
        map32=read31.pop(name32)
        assert work32['new_data_maps']=={name32:map32}
        assert work32['changes']['texture']==map32
        assert work32['before']['curves']==work32['after']['curves']
        assert work32['before']['shapes']==work32['after']['shapes']
    work32=parent32
assert work32['sha256']=='13fbb23cf31cd8b9766c2d1c51c1d065e6d0c043baac157a46a40cc86be32b5b'
assert len(read31)==47 and packed31(read31)==work32['after']['packed']
name31='TJ • V31 • Seat cheek'
map31=read31.pop(name31)
assert work32['new_data_maps']=={name31:map31}
assert work32['changes']['print_sha']==map31
assert len(read31)==46 and packed31(read31)==work32['before']['packed']
current31=work32
"""+code32[last32:]
assert code32.count('assert images.pop(name31)==map31')==1
code32=code32.replace('assert images.pop(name31)==map31','assert images.pop(name32)==map32 and images.pop(name31)==map31')
code32=code32.replace('also_verified=map31','also_verified=[map31,map32]')
exec(compile(code32,str(base32),'exec'))
