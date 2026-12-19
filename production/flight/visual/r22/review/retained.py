"""Re-read the 21 face settings on the selected descendant. Re-run
display selection and local cap tests against the new scene objects."""
from pathlib import Path
import hashlib,json
original=Path('production/flight/visual/r21/review/display.py')
ref=Path('production/evidence/mac-visual-r21/study.json')
assert hashlib.sha256(original.read_bytes()).hexdigest()=='681a2d5354297d6450b402d7bccfa7d6c5bb896e087d120b572ec697afe176b7'
doc=json.loads(ref.read_text())
src=original.read_text()
src=src.replace("spec21=study['changes']", """assert study['after']['packed']==doc['after']['packed']
assert study['after']['actions']==doc['after']['actions']
spec21=doc['changes']""")
src=src.replace('folder21=Path(__file__).resolve().parents[1]','folder21=original.parent.parent')
src=src.replace("surface=spec21","surface=spec21,inherited=sha(original),surface_source=sha(ref)")
exec(compile(src,str(original),'exec'))
