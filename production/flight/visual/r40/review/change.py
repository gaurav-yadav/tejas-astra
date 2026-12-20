"""Verify the one packed-image change on 40 before using any earlier
audit. No live data or images are substituted. The reconciled ledger
is used only to compare the recorded preceding image set.
"""
import bpy,json,hashlib
from pathlib import Path
area=Path(__file__).resolve().parent
source=Path('production/evidence/mac-visual-r40')
before=source.with_name('mac-visual-r39')
base=source.with_name('mac-visual-r13')
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text())
def directory_hash(table):
    return hashlib.sha256(json.dumps(table,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def check(study,images):
    prev=load(before/'study.json')
    assert study==load(source/'study.json')
    assert study['direct_parent_sha256']==prev['sha256']==digest(before/prev['file'])
    assert study['sha256']==digest(source/study['file'])
    art=study['changes']
    key='TEST FLIGHT • centre'
    assert art['name']==key and art['variant']=='column'
    assert not study['new_data_maps']
    assert study['delta']['packed']==dict(changed=[key],new=[],removed=[])
    assert {k for k,v in study['before'].items()if v!=study['after'][k]}=={'packed'}
    prior=load(before/'reopen.json')['packed']
    after=load(source/'reopen.json')['packed']
    assert len(prior)==len(after)==48 and images==after
    assert set(prior)==set(after) and [k for k in after if prior[k]!=after[k]]==[key]
    assert prior[key]==art['previous']==load(base/'manifest.json')['displays']['centre']['sha256']
    assert after[key]==art['image']==digest(area.parent/'centre.png')
    assert directory_hash(prior)==study['before']['packed']
    assert directory_hash(after)==study['after']['packed']
    tile=bpy.data.images[key]
    assert tile.users==1 and hashlib.sha256(tile.packed_file.data).hexdigest()==after[key]
    tree=bpy.context.scene.objects['SM_TJ_In_Display_centre'].material_slots[0].material.node_tree
    assert tree.nodes['Study 02 • Film'].image==tile
    assert list(tile.size)==[2800,2400]
    return prior

def verify_faces(main,lower):
    # Require a bijection at *every* original test time, including
    # transitions when one leg differs from the other two.
    current=load(source/'study.json')['changes']
    manifest=load(source/'manifest.json')
    samples=load(source/'inputs.json')
    assert manifest['layout']==current['layout']==samples['art']==digest(area/'layout.js')
    assert manifest['renderer']==digest(area/'render.mjs') and manifest['packer']==digest(area/'atlas.py')
    assert manifest['inputs']==digest(source/'inputs.json')
    assert samples['source']==lower['source']==main['source']
    assert samples['baseline']==main['inputs']==digest(base/'inputs.json')
    assert manifest['prior']==digest(base/'manifest.json')
    assert manifest['variant']==samples['variant']==current['variant']
    assert manifest['samples']==main['samples'] and len(manifest['samples'])==235
    old=main['displays']['centre']
    new=manifest['centre']
    assert new['sha256']==current['image'] and old['sha256']==current['previous']
    assert set(new)==set(old) and {k for k in new if old[k]!=new[k]}=={'sha256','drawings','tile_sha256'}
    assert new['count']==len(set(new['drawings']))==len(set(new['tile_sha256']))==41
    for q,v,t in zip(lower['keys'],samples['keys'],manifest['samples'],strict=True):
        assert t==v['f']==q['f']and q['gear']==v['gear']
        assert v['before']==q['tiles']['centre']
        assert old['drawings'].index(v['before'])==new['drawings'].index(v['centre'])
        q['tiles']['centre']=v['centre']
    main['displays']['centre']=new
    return dict(image=new['sha256'],samples=235,count=41,prior=old['sha256'],
        manifest=digest(source/'manifest.json'),method=digest(__file__))
