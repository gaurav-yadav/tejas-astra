"""Apply 14's leg, lamp, parent, ground, turn, roll and indication checks
to this copy. Read the fixed face inputs from 13 and verify the latest parent.
"""
from pathlib import Path
import hashlib
test=Path('production/flight/visual/r14/review/links.py')
assert hashlib.sha256(test.read_bytes()).hexdigest()=='b4474170737e35d79993d471bd16e53c5a72bef74aa3aa139336edb42ace484d'
src=test.read_text().replace("folder=Path.cwd()/'production/evidence/mac-visual-r13'","folder=Path(source['direct_parent']).parent")
src=src.replace("folder/'inputs.json'","Path('production/evidence/mac-visual-r13/inputs.json')")
src=src.replace("assert source['after']['packed']==orig['after']['packed']",
    "assert source['before']['packed']==orig['after']['packed'] and source['delta']['packed']==dict(changed=[],new=['TJ • V21 • Menu test'],removed=['UPPER TEST • key'])")
src=src.replace('report=dict(sha256=', 'report=dict(previous_check=sha(test),sha256=')
exec(compile(src,str(test),'exec'))
