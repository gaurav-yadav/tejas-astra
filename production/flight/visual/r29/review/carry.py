"""Repeat preserved gear, combined and seven-face tests on a direct
descendant of 28. Verify the chain and the unchanged actions and images
before binding the same tests to the source under consideration.
Usage -- retained | brace | combined clean | combined pair | combined combos
"""
import sys,json,hashlib,bpy
from pathlib import Path
i=sys.argv.index('--')+1
check=sys.argv.pop(i)
file=Path(bpy.data.filepath)
read=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
info=read(file.with_name('study.json'))
assert sha(file)==info['sha256']
edition=info['revision']
assert file.parent.name==edition and int(edition[-2:])>=29
walk=info
while walk['revision']!='mac-visual-r28':
    prior=Path(walk['direct_parent'])
    earlier=read(prior.with_name('study.json'))
    assert sha(prior)==walk['direct_parent_sha256']==earlier['sha256']
    assert int(walk['revision'][-2:])==int(earlier['revision'][-2:])+1
    assert walk['before']==earlier['after']
    for k in ('actions','packed','timeline'):assert walk['after'][k]==earlier['after'][k]
    walk=earlier
assert walk['sha256']=='53ee26f324f05885d99a4775e0cdba670cee3c940210ca59b49110ea6eb5f197'
previous=Path('production/flight/visual/r28/review')
selected=previous/(check+'.py')
guards={'brace':'e20e6ff47895a48559027b8c908cb6a86aea45c5d259a44b4c48d950b1473b03',
        'combined':'5971ed9bbc2a383fa81aff385c5e86ac811ea62ed432556997cde98deb390857',
        'retained':'8e5c29297c601f7c1b6a7992c894e652b5a21611dbadadc9bb3f42c086cddb89'}
assert sha(selected)==guards[check]
text=selected.read_text()
if check=='retained':
    text=text.replace('here28=Path(__file__).resolve().parent','here28=previous.resolve()')
    text=text.replace("assert active['direct_parent_sha256']==meta", "assert walk['direct_parent_sha256']==meta")
    text=text.replace("assert active['before']==meta","assert walk['before']==meta")
    text=text.replace("assert active['delta']['actions']","assert walk['delta']['actions']")
    text=text.replace("assert study['before']['actions']==read(v21/", "assert walk['before']['actions']==read(v21/")
else:
    text=text.replace('mac-visual-r28',edition).replace(walk['direct_parent_sha256'],info['direct_parent_sha256'])
exec(compile(text,str(selected),'exec'))
