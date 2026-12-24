"""Compare a reopened candidate with its parent and V1c. Never writes a model."""
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
W=ROOT/'.research/mk1-exterior'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads(f.read_text())
def audit(tag):
    a=read(W/f'tests/{tag}-audit.json')
    assert a['source']==sha(W/f'models/{tag}.blend')
    return a
def delta(a,b):return sorted(k for k in a if a[k]!=b.get(k))
def motion(name,mode):
    m=read(W/f'tests/{name}-{mode}-full.json')
    assert m['sha256']==sha(W/f'models/{name}.blend') and m['nposes']==len(m['samples'])==491
    basefile=W/f'tests/v1c-{mode}-full.json'
    if not basefile.exists():basefile=ROOT/f'production/evidence/h01-v1/tests/v1c-{mode}-full.json'
    old=read(basefile)
    assert old['sha256']==sha(W/'models/v1c.blend') and m['frames']==old['frames']
    for a,b in zip(old['samples'],m['samples'],strict=True):
        for k in ('frame','controls','wheels'):assert a[k]==b[k],(a['frame'],k)
    assert not m['contacts'] and not m['findings'],list(m['contacts'])
    return dict(frames=m['nposes'],checked=m['checked'],contacts=0,matched=['controls','wheel bounds','tyre floor samples'])
def review(name,parent):
    a=audit('v1c');p=audit(parent);b=audit(name)
    rec=read(W/f'models/{name}.json')
    assert p['source']==rec['upstream'] and b['source']==rec['sha256']
    for key in ('actions','timeline','worlds','lights','libraries','lighting','pair_excluded'):
        assert a[key]==b[key],key
    assert not any(b[k] for k in ('external_dependencies','unpacked','libraries'))
    assert b['pair_excluded']
    assert a['scene']['camera']==b['scene']['camera']=='Review • Eye'
    assert set(a['objects'])<=set(p['objects'])<=set(b['objects'])
    # V6 replaced four open sheets with explicit double-sided, closed
    # geometry. Verify the exact conversion and keep every other original
    # object field, including the mesh data name and parent, invariant.
    objects=a['objects'].copy()
    rolled=[]
    if 'SM_TJ_V6_Scoop_Brow' in b['objects']:
        for part in ['BackInlet','CrownReturn']:
            for side in 'LR':
                n=f'SM_TJ_{part}_{side}'
                assert a['objects'][n]['modifiers']==[['Thin return','SOLIDIFY']]
                assert a['topology'][n]['boundary_edges']>0
                objects[n]=dict(a['objects'][n],modifiers=[])
                topo=b['topology'][n]
                assert topo['islands']==1 and topo['nonmanifold_edges']==0
                assert topo['signed_volume']>0 and not topo['inconsistent_winding']
                rolled.append(n)
        if 'SM_TJ_V6_Scoop_Brow' in p['objects']:
            assert not delta(p['objects'],b['objects'])
        else:
            assert 'scoops' in rec['modules'] and 'shoulder' in rec['modules']
    assert not delta(objects,b['objects']),delta(objects,b['objects'])
    for key in ('visibility','transforms','owners'):
        changes=delta(a[key],b[key])
        assert not changes,(key,changes)
    for key in ('images','packed'):
        assert not delta(a[key],b[key]),key
    # Check the saved mesh, UVs, parent transforms, slots, materials and controls
    # used by the canopy, hardware and interior independently of this revision.
    cabin={n for n,v in a['objects'].items() if any(c.startswith(('03  |  Cockpit','11','H01 • 01','H01 • 02')) for c in v['collections'])}
    assert len(cabin)>25
    for k in ('geometry','topology','uv','face_slots','materials'):
        assert not cabin.intersection(delta(a[k],b[k])),k
    finishes={q[1] for n in cabin for q in a['materials'].get(n,[]) if q[1]}
    assert not finishes.intersection(delta(a['material_digests'],b['material_digests']))
    added=sorted(set(b['objects'])-set(p['objects']))
    assert added==rec['added']
    changed=delta(p['geometry'],b['geometry'])
    keys=('zero_area_faces','zero_length_edges','inconsistent_winding','isolated_vertices','wire_edges','multi_face_edges')
    for n in changed+added:
        if n not in b['topology']:continue
        issues=[k for k in keys if b['topology'][n][k]>p['topology'].get(n,{}).get(k,0)]
        assert not issues,(n,issues)
        if n in added:
            assert b['objects'][n]['parent'] and b['uv'][n]['active'],n
    count=lambda a:sum(q['triangles'] for n,q in a['topology'].items()if n.startswith('SM_TJ_'))
    joints=read(W/f'tests/{name}-interfaces.json')
    assert joints['sha256']==b['source']
    assert not joints['review'],joints['review'][:2]
    motions={k:motion(name,k) for k in ('clean','pair')}
    return dict(saved=b['source'],parent=p['source'],blender=b['blender'],objects=len(b['objects']),
                explicit_returns=rolled,packed=len(b['packed']),new_maps={k:v for k,v in b['packed'].items()if p['packed'].get(k)!=v},
                newly_parented=added,changed_geometry=changed,changed_uv=delta(p['uv'],b['uv']),
                mesh_triangle_delta=count(b)-count(p),changed_existing_materials=delta(p['material_digests'],b['material_digests']),
                preserved=dict(actions=len(a['actions']),cabin_objects=len(cabin),cabin_materials=len(finishes),
                               original_packed_images=len(a['packed']),camera=b['scene']['camera']),
                sampled_motion=motions,interfaces={key:len(q) for key,q in joints['frames'].items()},
                local_flags=0,open='Image review required. Sampled poses and nominated contacts only. DCS, LOD and export untested.')
if __name__=='__main__':
    name,parent=sys.argv[1:]
    log=review(name,parent)
    path=W/f'tests/{name}-summary.json'
    path.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n')
    print(log['saved'],log['objects'],'objects',log['mesh_triangle_delta'],'added raw mesh triangles',log['preserved'])
