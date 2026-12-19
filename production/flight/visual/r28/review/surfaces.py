"""Repeat all earlier overlap pairs, including the two new narrow rear
edges as separate groups and the matching shoulders as fixed neighbours.
"""
from pathlib import Path
import hashlib
prior=Path('production/flight/visual/r20/review/surfaces.py')
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='6ec21e87d45b54e68397dc1cd59a4666113c9cd49babb6aba182c97b550552d8'
extra="""
old="('MainSupport','FrontLeaf','FrontDoor','MainLeaf')"
assert code.count(old)==1
code=code.replace(old,"('MainSupport','FrontLeaf','FrontDoor','MainLeaf','FrontReturn')")
"""
code28=prior.read_text().replace('exec(compile(code,str(test)',extra+'exec(compile(code,str(test)')
code28=code28.replace('in_region=visible.intersection(static)',"""for side in 'LR':
    assert 'FrontShoulder_'+side in static
    assert groups['FrontReturn_'+side]==['FrontReturn_'+side]
    assert s.objects['CTRL_TJ_FrontReturn_'+side].animation_data.action==s.objects['CTRL_TJ_FrontDoor_'+side].animation_data.action
in_region=visible.intersection(static)""").replace('record.update(earlier_probe=', 'record.update(previous_review=sha(prior),earlier_probe=')
exec(compile(code28,str(prior),'exec'))
