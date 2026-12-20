"""Repeat the exact main and upper display test on an integrated descendant.
Use the original manifests and face definitions, the new scene and the new file hashes.
"""
import hashlib,json
from pathlib import Path
earlier=Path('production/evidence/mac-visual-r15')
module=Path('production/flight/visual/r15/review/check.py')
assert hashlib.sha256(module.read_bytes()).hexdigest()=='d14993f5a8005a2a3c75c182d9f7434cfe0091281fce2d789444248fbabd97be'
controls=json.loads((earlier/'study.json').read_text())
src=module.read_text()
for key in ('inputs.json','manifest.json'):
    src=src.replace('file.with_name(\''+key+'\')',"(earlier/'"+key+"')")
src=src.replace("study['changes']", "controls['changes']").replace('here=Path(__file__).parent','here=module.parent')
src=src.replace('result=dict(source=', "assert not keys['face_intersections']\nresult=dict(original_test=sha(module),reference=sha(earlier/'study.json'),source=")
exec(compile(src,str(module),'exec'))
