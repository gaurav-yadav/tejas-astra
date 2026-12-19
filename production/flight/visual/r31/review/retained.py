"""Run existing motion and seven-sheet checks on the 31 seat artwork.
Require the exact original 46 maps, one verified static addition, unchanged
actions and a continuous chain back through the last motion edit on 28.
Pass -- retained, links, edge, brace or combined clean|pair|combos.
"""
import sys,json,hashlib,bpy
from pathlib import Path
def digest31(raw):
    return hashlib.sha256(raw).hexdigest()
def packed31(values):
    return digest31(json.dumps(values,sort_keys=True,ensure_ascii=False).encode())
def load31(path):
    meta=json.loads(path.with_name('study.json').read_text())
    assert meta['sha256']==digest31(path.read_bytes()) and meta['file']==path.name
    return meta
def checked31(filename,expected):
    test=Path('production/flight/visual')/filename
    assert digest31(test.read_bytes())==expected
    return test,test.read_text()
def change31(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
assert bpy.app.background and bpy.context.scene.frame_current==1
selected31=load31(Path(bpy.data.filepath))
assert selected31['revision']=='mac-visual-r31'
read31={im.name:digest31(im.packed_file.data) for im in bpy.data.images if im.packed_file}
assert len(read31)==47 and packed31(read31)==selected31['after']['packed']
name31='TJ • V31 • Seat cheek'
map31=read31.pop(name31)
assert selected31['new_data_maps']=={name31:map31}
assert selected31['changes']['print_sha']==map31
assert len(read31)==46 and packed31(read31)==selected31['before']['packed']
current31=selected31
ancestors31={}
for version31 in (30,29,28,27):
    previous31=load31(Path(current31['direct_parent']))
    assert previous31['revision']=='mac-visual-r'+str(version31)
    assert previous31['sha256']==current31['direct_parent_sha256']
    assert previous31['after']==current31['before']
    assert previous31['after']['packed']==packed31(read31)
    if version31>=28:
        for k31 in ('actions','timeline','eyes','curves'):
            assert current31['after'][k31]==previous31['after'][k31]
    ancestors31[version31]=previous31
    current31=previous31
assert ancestors31[28]['sha256']=='53ee26f324f05885d99a4775e0cdba670cee3c940210ca59b49110ea6eb5f197'
i31=sys.argv.index('--')+1
job31=sys.argv.pop(i31)
rev31=selected31['revision']
if job31=='edge':
    p31,src31=checked31('r30/review/edge.py','bda64256e2378f2e85ba7351bf55e7843e33441812d7f2b95d38092e83b955ec')
    src31=change31(src31,"in ('mac-visual-r29','mac-visual-r30')","==rev31")
elif job31=='links':
    p31,src31=checked31('r28/review/links.py','60e4a19eff8f1b2400b96b4b75747495af2122362b6ff51f360c3a0d96e4edd1')
    guard31='exec(compile(src,str(test)'
    src31=change31(src31,guard31,"src=change31(src,\"assert source['after']['packed']==orig\",\"assert source['before']['packed']==orig\")\n"+guard31)
elif job31=='retained':
    # The 27 check looks up its own art and replays 26's original frame
    # and UV assertions. Compare the known 26 maps after removing only
    # the verified static additions in 31 and 27 from the digest input.
    p31,src31=checked31('r27/review/retained.py','3608e4458fcd9a6a1f7357df0bdf886f3b4bd725cd473516b60db141bc0d4e64')
    src31=change31(src31,'here27=Path(__file__).resolve().parent','here27=p31.resolve().parent')
    section31=src31[src31.index("meta=json.loads("):src31.index("def packed_digest(")]
    src31=change31(src31,section31,"""meta=ancestors31[27]
parent=load31(Path(meta['direct_parent']))
assert meta['direct_parent_sha256']==art.PARENT==parent['sha256']
assert meta['before']==parent['after'] and meta['new_data_maps']=={art.IMAGE:art.DIGEST}
assert ancestors31[28]['delta']['actions']==dict(changed=['AN_TJ_BraceSilhouette','AN_TJ_Roll_Front_L','AN_TJ_Roll_Front_R'],new=[],removed=[])
""")
    src31=change31(src31,'assert len(images)==46','assert images.pop(name31)==map31 and len(images)==46')
    guard31="exec(compile(original,str(src),'exec'))"
    src31=change31(src31,guard31,"original=change31(original,\"assert study['after']['actions']==read(v21/\",\"assert ancestors31[28]['before']['actions']==read(v21/\")\n"+guard31)
    src31=change31(src31,"report=dict(source=meta['sha256']","report=dict(source=selected31['sha256'],also_verified=map31,prior_test=sha(p31)")
else:
    previous_tests={'brace':'e20e6ff47895a48559027b8c908cb6a86aea45c5d259a44b4c48d950b1473b03',
                    'combined':'5971ed9bbc2a383fa81aff385c5e86ac811ea62ed432556997cde98deb390857'}
    p31,src31=checked31('r28/review/'+job31+'.py',previous_tests[job31])
    src31=src31.replace('mac-visual-r28',rev31).replace(ancestors31[27]['sha256'],selected31['direct_parent_sha256'])
exec(compile(src31,str(p31),'exec'))
