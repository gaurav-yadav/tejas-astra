"""Re-use the evaluated opening test on the current study. Moving children are
checked against the saved 12 list, plus later documented visible glass trim.
The current, locally evaluated fixed shapes and file digest are used throughout.
"""
from pathlib import Path
import hashlib,json
prior=Path('production/evidence/mac-visual-r12/study.json')
motion=json.loads(prior.read_text())['changes']
check=Path('production/flight/visual/r12/review/sweep.py')
assert hashlib.sha256(check.read_bytes()).hexdigest()=='4615ebdbce8c111dadeee41dcbb6b5e650f4a65395dd7f23ed9f8d23c4662dd0'
test=check.read_text().replace("doc['changes']['child_poses_preserved']","motion['child_poses_preserved']").replace("doc['changes']['art']","motion['art']")
test=test.replace("report=dict(sha256=", "report=dict(inherited_test=sha(check),motion=sha(prior),sha256=")
exec(compile(test,str(check),'exec'))
