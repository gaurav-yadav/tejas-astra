"""Replay all seven faces with the installed centre sheet in 40.
The real packed-image ledger is checked against the current record.
Only historical ledger comparisons see the earlier image hashes.
"""
from pathlib import Path
import sys
home40=Path(__file__).resolve().parent
sys.path.insert(0,str(home40))
import change
base40=home40.parents[1]/'r34/review/display.py'
assert change.digest(base40)=='e7863b36c50314d33188a6db2807a7f8a3504e9350ff82b9ede73b9e62457cde'
method40=base40.read_text()
def edit40(old,new):
    global method40
    assert method40.count(old)==1,old
    method40=method40.replace(old,new)
edit40('origin=Path(__file__).resolve().parent','origin=base40.parent')
edit40("assert packed_sha(packed)==current['after']['packed']==approved['after']['packed']",
       """assert packed_sha(packed)==current['after']['packed']==chain['mac-visual-r40']['after']['packed']
packed=change.check(chain['mac-visual-r40'],packed)
assert packed_sha(packed)==approved['after']['packed']""")
edit40("exec(compile(code,str(origin26),'exec'))",
       """code=substitute(code,"times=[j['f']for j in lower", "centre40=change.verify_faces(main,lower)\\ntimes=[j['f']for j in lower")
code=substitute(code,'result=dict(original_test=', 'result=dict(centre40=centre40,original_test=')
exec(compile(code,str(origin26),'exec'))""")
exec(compile(method40,str(base40),'exec'))
