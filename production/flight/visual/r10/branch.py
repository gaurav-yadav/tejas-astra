"""Single-use branch from 09. Keep the existing guard for all but the two panels.
Use -- 10 trial NAME on 09, -- 10 verify and -- 10 select on the resulting copy.
"""
import hashlib,sys
from pathlib import Path
assert sys.argv[sys.argv.index('--')+1]=='10'
frozen=Path(__file__).resolve().parents[1]/'finish_branch.py'
assert hashlib.sha256(frozen.read_bytes()).hexdigest()=='ea0ce19cf69031d1a2b33e9eff7c7e08b3580b9bc06a1fd2319a3a5e23a187ae'
body=frozen.read_text()
def panel_diff(old,cur):
    retired=pass_art.retire()
    permitted={'SM_TJ_Body'}
    result={'packed':dict(changed=[],new=[],removed=[])}
    for k in old:
        a,b=old[k],cur[k]
        if k in ['actions','eyes','lighting','packed']:
            assert a==b,k
            continue
        gone=set(a)-set(b)
        change={n for n in a.keys()&b.keys()if a[n]!=b[n]}
        added=set(b)-set(a)
        assert all(n.split(' / ')[0]in retired for n in gone),(k,gone)
        assert all(n.split(' / ')[0]in permitted for n in change),(k,change)
        if k in ['objects','curves']:assert not change
        assert all(n.startswith(('SM_TJ_AirBrake','REF_TJ_AirBrake')) for n in added),(k,added)
        if k=='objects':assert gone==retired and len(added)>=4
        if k=='shapes':assert change==permitted
        result[k]=dict(changed=sorted(change),new=sorted(added),removed=sorted(gone))
    return result
assert body.count('delta=diff(a,b)')==1
exec(compile(body.replace('delta=diff(a,b)','delta=panel_diff(a,b)'),str(frozen),'exec'))
