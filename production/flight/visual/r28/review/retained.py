"""Run the 27 surround check and its 26 display selection test, with the
same artwork but a revised diagonal and two changed wheel actions in 28."""
import sys,json,hashlib,bpy
from pathlib import Path
here28=Path(__file__).resolve().parent
test=here28.parents[1]/'r27/review/retained.py'
assert hashlib.sha256(test.read_bytes()).hexdigest()=='3608e4458fcd9a6a1f7357df0bdf886f3b4bd725cd473516b60db141bc0d4e64'
code=test.read_text().replace('here27=Path(__file__).resolve().parent','here27=test.parent')
start=code.index('meta=json.loads(')
end=code.index('def packed_digest(')
code=code[:start]+"""active=json.loads(model.with_name('study.json').read_text())
assert art.sha(model.read_bytes())==active['sha256']
prev=Path('production/evidence/mac-visual-r27')
meta=json.loads((prev/'study.json').read_text())
assert active['direct_parent_sha256']==meta['sha256']==art.sha((prev/meta['file']).read_bytes())
assert active['before']==meta['after'] and active['new_data_maps']=={}
assert active['after']['packed']==meta['after']['packed']
assert meta['direct_parent_sha256']==art.PARENT
parent=json.loads(Path(meta['direct_parent']).with_name('study.json').read_text())
assert meta['before']==parent['after'] and meta['new_data_maps']=={art.IMAGE:art.DIGEST}
assert active['delta']['actions']==dict(changed=['AN_TJ_BraceSilhouette','AN_TJ_Roll_Front_L','AN_TJ_Roll_Front_R'],new=[],removed=[])
"""+code[end:]
code=code.replace("exec(compile(original,str(src),'exec'))","""guard="assert study['after']['actions']==read(v21/'study.json')['after']['actions']"
assert original.count(guard)==1
original=original.replace(guard,"assert study['before']['actions']==read(v21/'study.json')['after']['actions']")
exec(compile(original,str(src),'exec'))""")
code=code.replace("report=dict(source=meta['sha256']", "report=dict(check27=sha(test),source=active['sha256']")
exec(compile(code,str(test),'exec'))
