"""Run the earlier animation checks on 40 and copies with identical
artwork and actions. Verify 40's single image change in both directions.
"""
from pathlib import Path
import hashlib,sys
home40=Path(__file__).resolve().parent
sys.path.insert(0,str(home40))
import change
base40=home40.parents[1]/'r32/review/retained.py'
assert change.digest(base40)=='614759f296de6370990e2322af0cb73e4050d115dcedc3d9c46364073775d4e5'
method40=base40.read_text()
assert method40.count('assert 32<=seq32<=39')==method40.count('    if index32>32:')==1
method40=method40.replace('assert 32<=seq32<=39','assert 40<=seq32<=49')
method40=method40.replace('    if index32>32:',"""    if index32==40:
        read31=change.check(work32,read31)
    elif index32>32:""")
exec(compile(method40,str(base40),'exec'))
