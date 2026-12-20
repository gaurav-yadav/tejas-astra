"""Keep the 14 wheel, lamp, turn, parent and body checks. Change the
front illustrated spin comparison to match the revised artwork."""
from pathlib import Path
import hashlib
test=Path('production/flight/visual/r14/review/links.py')
assert hashlib.sha256(test.read_bytes()).hexdigest()=='b4474170737e35d79993d471bd16e53c5a72bef74aa3aa139336edb42ace484d'
src=test.read_text()
substitutions=[
 ("folder=Path.cwd()/'production/evidence/mac-visual-r13'","folder=Path(source['direct_parent']).parent"),
 ("folder/'inputs.json'","Path('production/evidence/mac-visual-r13/inputs.json')"),
 ("roll[0][-1]*1.5","roll[0][-1]*1.875"),
 ("report=dict(sha256=", "report=dict(previous_check=sha(test),roll_ratio=1.875,sha256=")]
for old,new in substitutions:
    assert src.count(old)==1
    src=src.replace(old,new)
exec(compile(src,str(test),'exec'))
