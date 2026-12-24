"""Compare saved-file surveys and sampled visual-motion checks. No scene access.
From project root run .venv/bin/python -B production/flight/visual/h01-v1/verify.py
after the Blender surveys. Pass --revised for V1b, --finish for V1c. This is a regression screen, not art approval.
"""
import sys
import hashlib
import json
from pathlib import Path

C = Path(__file__).resolve().parent
E = C.parents[2] / 'evidence' / 'h01-v1'
P = E.parents[2]
T = E / 'tests'


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair(names):
    return {'SM_TJ_' + n + '_' + side for n in names.split() for side in 'LR'}


def diff(x, y):
    assert set(x) <= set(y), sorted(set(x)-set(y))
    return sorted(k for k in x if x[k] != y[k])


def check(revised=False,finish=False):
    label='v1c' if finish else 'v1b' if revised else 'v1'
    study=load(E/('study-c.json' if finish else 'study-b.json' if revised else 'study.json'))
    parent = sha(P/'Tejas-Mk1.blend')
    target = sha(E/study['file'])
    if finish:
        assert sha(E/study['parent'])==study['direct_parent_sha256']==load(E/'reopen-b.json')['sha256']
        assert study['first_integrated_sha256']==load(E/'reopen.json')['sha256']
    elif revised:
        assert sha(E/study['parent'])==study['direct_parent_sha256']==load(E/'reopen.json')['sha256']
    assert parent == study['upstream_sha256' if revised else 'direct_parent_sha256'] == load(E.parent/'hardware-h01/reopen.json')['sha256']
    assert target == study['sha256'] and parent != target
    if (E/'source/Tejas-Mk1.blend').exists():
        assert sha(E/'source/Tejas-Mk1.blend') == parent
    for name, expected in study['scripts'].items():
        assert sha(C/name) == expected, name
    before, after = [load(T / (k+'-audit.json')) for k in ('h01', label)]
    assert before['source'] == parent and after['source'] == target
    assert before['script'] == after['script'] == sha(C/'audit.py')
    if finish:
        previous=load(T/'v1b-audit.json')
        assert previous['source']==study['direct_parent_sha256']
        scope={'geometry':pair('V1_Margin'), 'uv':pair('V1_Margin'), 'topology':pair('V1_Margin'),
               'trees':{'materials/H01 • Airframe  /  panel under sill/node_tree'},
               'material_digests':{'H01 • Airframe  /  panel under sill'}}
        assert set(diff(previous,after))==set(scope)|{'file','source'}
        for key,items in scope.items():
            assert set(previous[key])==set(after[key]) and set(diff(previous[key],after[key]))==items,key
    for k in ('blender','actions','owners','packed','layers','libraries','unpacked','external_dependencies',
              'timeline','lighting','lights','collections','worlds','pair_excluded'):
        assert before[k] == after[k], k
    for k in ('libraries','external_dependencies','unpacked'):
        assert not after[k]
    assert after['pair_excluded'] and after['scene']['camera'] == 'Review • Eye'
    assert len(after['packed']) == len(after['images']) == 62 and len(after['actions']) == 32
    assert len(after['objects']) == study['objects'] and len(before['objects']) == 672
    assert diff(before['scene'],after['scene']) == ['objects']
    added = sorted(set(after['objects'])-set(before['objects']))
    for n in added:
        assert n.startswith('SM_TJ_V1_') and after['objects'][n]['type']=='MESH'
        assert after['uv'][n]['active'] and after['objects'][n]['parent']
        vis=after['visibility'][n]
        assert vis['hide_viewport']==vis['hide_render']==n.startswith(('SM_TJ_V1_ChuteOpen_', 'SM_TJ_V1_Fabric'))
    for k in ('transforms','visibility','emission'):
        assert not diff(before[k],after[k]), k
    for n, obj in before['objects'].items():
        assert set(diff(obj, after['objects'][n])) <= {'data'}, n
    lamps = pair('LightFrame LightFace LightGlass LightMask')
    rear = {'SM_TJ_FinBase'}
    allowed = {
        'geometry': lamps | rear | pair('AirBrakeDiagonal ForkStay UpperFork MainDoor MainDoorEdge MainDoorInset MainLeaf MainLeafEdge MainLeafInset V05_DoorFairing'),
        'objects': lamps | rear,
        'face_slots': rear | pair('CapRim LightGlass LightMask'),
        'uv': rear | lamps | pair('Wing MainDoor'),
        'materials': rear | {'SM_TJ_FrontBrace'} | pair('AirBrakeDiagonal AirBrakeLining AirBrakeReturn CapRim Fork ForkEdge ForkStay UpperFork LightFace LightFrame LightGlass TankBlend TankShell Wing'),
        'trees': {'materials/H01 • Airframe  /  panel under sill/node_tree','materials/M_TJ_Lens/node_tree'},
        'material_digests': {'H01 • Airframe  /  panel under sill','M_TJ_Lens','M_TJ_TankGrey','M_TJ_ReturnGrey'},
    }
    if revised:
        wells={f'SM_TJ_Main_{s}Well{p}' for s in 'LR' for p in ('','Back')}
        allowed['geometry'] |= wells | pair('AirBrake')
        allowed['materials'] |= {x for x in wells if x.endswith('Well')} | pair('FrontDoor') | {'SM_TJ_Body'}
        allowed['uv'] |= pair('AirBrake')
        allowed['face_slots'].add('SM_TJ_Body')
    changes={}
    for k,expected in allowed.items():
        changes[k]=diff(before[k],after[k])
        assert set(changes[k])==expected, (k, set(changes[k])^expected)
    for n in pair('Wing'):
        a,b=before['uv'][n],after['uv'][n]
        assert a['active']==b['active'] and b['layers'][:len(a['layers'])]==a['layers']
        assert [v[0] for v in b['layers'][len(a['layers']):]]==['UV_V1_WingPrintA','UV_V1_WingPrintB']
    for n in before['images']:
        assert before['images'][n][:-1]==after['images'][n][:-1],n
    shapes=after['topology']
    sheets={}
    for n in set(added)|set(diff(before['topology'],shapes)):
        q=shapes[n]
        for k in ('zero_length_edges','zero_area_faces','inconsistent_winding','multi_face_edges','isolated_vertices','wire_edges'):
            assert not q[k], (n,k,q[k])
        assert q['signed_volume'] is None or q['signed_volume']>0,n
        if q['boundary_edges'] != before['topology'].get(n,{}).get('boundary_edges',0):
            sheets[n]=q['boundary_edges']
    expected=pair('V1_ChinDots V1_FloorGrille V1_Service V1_SkinWing V1_HousingInk')
    expected.update('SM_TJ_V1_'+n for n in ('LowerInsets','LowerSlots','ChinPair','FabricCanopy'))
    assert set(sheets)==expected,set(sheets)^expected
    def triangles(d):
        return sum(q['triangles'] for k,q in d['topology'].items() if k.startswith('SM_TJ_'))
    motion={}
    for option in ('clean','pair'):
        a,b=[load(T/(k+'-'+option+'-full.json')) for k in ('base',label)]
        assert a['script']==b['script']==sha(C/'motion_test.py')
        assert a['source']==parent and b['source']==target
        assert a['frames']==b['frames'] and len(b['frames'])==491
        assert a['tanks']==b['tanks']==(option=='pair')
        assert a['optional_in_region']==b['optional_in_region']
        for x,y in zip(a['samples'],b['samples'],strict=True):
            for k in ('frame','wheels','controls'):
                assert x[k]==y[k],(option,k,x['frame'])
        assert not a['findings'] and not b['findings']
        motion[option]=dict(poses=b['nposes'],comparisons=[a['checked'],b['checked']],
                            findings=[len(a['findings']),len(b['findings'])],
                            optional_in_region=b['optional_in_region'],controls_and_wheel_bounds_unchanged=True)
    q=load(T/(label+'-interfaces.json'))
    assert q['sha256']==target and q['script_sha256']==sha(C/'interfaces.py')
    assert q['joint_reference']['sha256']==sha(C/'links.py')
    assert not q['review'],q['review'][:5]
    return dict(revision=study['revision'],file=study['file'],sha256=target,parent=parent,
        blender=after['blender'],objects=[len(before['objects']),len(after['objects'])],
        mesh_triangles_including_hidden=[triangles(x) for x in (before,after)],
        optional_fabric_triangles=study['notes']['fabric']['triangles'],
        material_datablocks=[len(x['material_digests']) for x in (before,after)],
        image_user_count_changes=diff(before['images'],after['images']),
        unchanged_packed_images=len(after['packed']),unchanged_actions=len(after['actions']),
        original_transforms_visibility_parenting_preserved=True,active_camera=after['scene']['camera'],
        timeline=after['timeline'],added=added,changes=changes,intentional_open_edges=sheets,
        gear=motion,interfaces=dict(poses={k:len(v) for k,v in q['frames'].items()},
            unique=len(q['samples']),motion=q['motion'],flags=q['review']),
        limits="Includes authoring meshes. Excludes evaluated modifier and curve cost. No runtime, visual or continuous clearance verdict.")


if __name__=='__main__':
    assert __debug__ and Path.cwd().resolve()==P
    assert sys.argv[1:] in ([],['--revised'],['--finish'])
    finish='--finish' in sys.argv
    revised='--revised' in sys.argv or finish
    record=check(revised,finish)
    path=E/('reopen-c.json' if finish else 'reopen-b.json' if revised else 'reopen.json')
    if path.exists():
        assert load(path)==record
    else:
        path.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
    print('Reverified',record['sha256'],record['objects'],record['mesh_triangles_including_hidden'])
