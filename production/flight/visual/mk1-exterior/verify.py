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
# Saved V20 control and inherited transform signatures. Verify the
# pre-existing 100 against V1c and every affected descendant vs V19.
def digest20(data):
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

POST_ACTIONS=['AN_TJ_GearRetract_FrontSupport','AN_TJ_NoseTurn']
POST_HOOKS=['SM_TJ_UpperFork_L','SM_TJ_UpperFork_R','SM_TJ_V3_NoseStroke']

def stroke52(mesh):
    return mesh['objects']['SM_TJ_UpperFork_L']['modifiers']==[['Upper seat','HOOK']]

def stance_art(tag,base,parent,candidate,rec):
    changes=delta(base['actions'],candidate['actions'])
    assert set(candidate['actions'])==set(base['actions'])
    if stroke52(candidate):
        assert all(k in changes for k in POST_ACTIONS)
        assert digest20({k:candidate['actions'][k] for k in POST_ACTIONS})=='8b7fef29b46b0478ca13630c350969bbc7dcec731cd238214bb7e64d09035d15'
        changes=[k for k in changes if k not in POST_ACTIONS]
    if not changes:
        assert 'stance' not in rec['modules'] and candidate['actions']==parent['actions']
        return None
    assert set(changes)=={'AN_TJ_'+kind+'_'+sd for kind in ('Roll_Main','GearRetract_MainSupport')for sd in 'LR'}
    assert digest20({k:candidate['actions'][k]for k in changes})=='358427640c537195fa6267598df91a3e03a4305331fee04760762cedb49fe83c'
    if 'stance' not in rec['modules']:
        if 'slide' in rec['modules']:
            assert delta(parent['actions'],candidate['actions'])==POST_ACTIONS
        else:
            assert parent['actions']==candidate['actions']
        if not set(rec['modules']).intersection(('door_corner','knee')):
            return dict(inherited=changes)
        return wheel_seats(tag,base,candidate)
    assert rec['modules']==['stance'] and not rec['added'] and base['actions']==parent['actions']
    affected=delta(parent['transforms'],candidate['transforms'])
    assert len(affected)==112
    assert digest20({n:candidate['transforms'][n]for n in affected})=='7d586602c09fcccf3524381af710b6e9c2c133e958d98b92230a3b86f82e65c0'
    assert set(delta(parent['geometry'],candidate['geometry']))=={
        'SM_TJ_'+stem+'_'+sd for sd in 'LR' for stem in ('Axle','MainInnerCap','V4_MainLine')}
    for k in ('uv','face_slots','materials','material_digests','packed','images'):
        assert parent[k]==candidate[k],k
    return wheel_seats(tag,base,candidate)

def wheel_seats(tag,base,candidate):
    record=read(W/f'tests/{tag}-stance.json')
    assert record['sha256']==candidate['source'] and record['script']==sha(Path(__file__).with_name('stance_check.py'))
    assert set(record['sides'])==set('LR')
    for row in record['sides'].values():
        assert row['frames']==491 and len(row['seats'])==2 and not row['crossings']
        assert row['roll_error']<.00003 and row['seat_error']<.000005
        assert [d['channels'] for d in row['actions']]==[7,3]
        for f in row['actions']:
            assert f['base']==base['actions'][f['action']]['digest']
    return record

def main_pose(old,new,new_tread=False):
    """Compare both arms to the intended pose, including interpolated frames."""
    import numpy as np
    assert old['frame']==new['frame']
    assert set(old['wheels'])==set(new['wheels'])
    for k in old['wheels']:
        if k.startswith('Front_') and not new_tread:
            assert old['wheels'][k]==new['wheels'][k]
    for side,sign in [('L',1),('R',-1)]:
        hub=np.array((-.45,sign*.733,.613594-1.776))
        name='MainSupport_'+side
        a,b=[np.array(row['controls'][name])for row in (old,new)]
        C=a[:3,:3]@hub+a[:3,3]
        distance=max(0.,1.353-C[1]*sign)
        t=max(0.,1.-distance/.351)**1.78
        x,y,z=np.radians([3.5*sign*t,3.25*t,17.55*sign*t])
        cx,cy,cz=np.cos([x,y,z])
        sx,sy,sz=np.sin([x,y,z])
        R=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
        step=-np.array([.106,.195*sign,0.])*t
        Q=a[:3,:3]@R
        err=np.max(np.abs(Q-b[:3,:3]))
        huberr=np.max(np.abs((C+step)-(b[:3,:3]@hub+b[:3,3])))
        u,v=[row['wheels']['Main_'+side+'Tyre']for row in (old,new)]
        floor=abs(v['floor']-u['floor'])
        bounderr=np.max(abs(np.array(u['bounds'])+step-np.array(v['bounds'])))
        # The added Bezier tracks interpolate between the old key times.
        # Require the actual endpoint positions and ground height more tightly.
        bound=.000002 if old['frame']<=249 or old['frame']>=557 or 286<=old['frame']<=520 else .0005
        assert max(err,huberr,bounderr)<bound and floor<min(.000032,bound),(side,old['frame'],err,huberr,bounderr,floor)
        yield [float(n) for n in [err,huberr,bounderr,floor]]

def upper52(a,b):
    # Predict the artist's offset from the old sampled matrix, including
    # its fade into the original fold. Check each translation and axis.
    from math import sqrt
    d=max(0.,min(1.,(1.743-a[2][3])/.236))
    u=max(0.,min(1.,(sqrt(abs(.5-.5*a[0][0]))-.002)/.253))
    dz=.153*d*(1.-u*u*(3.-2.*u))
    for r,q in zip(a,b,strict=True):
        assert r[:3]==q[:3]
        assert abs(r[3]+(r[2]-.166*r[0])*dz-q[3])<.000002

def front_controls(a,b,stance=False,slide=False,narrow=False):
    """Independently predict the two pairs of corrected axes in root space."""
    assert a.keys()==b.keys()
    for name,orig in a.items():
        side=1 if name.endswith('_L') else -1
        if stance and name in ('MainSupport_L','MainSupport_R'):
            # These two controls are checked by main_pose below.
            continue
        if slide and name=='FrontSupport':
            upper52(orig,b[name])
            continue
        if name in ('FrontReturn_L','FrontReturn_R'):
            # Left multiply by the half-turn and translate its origin.
            signs=(-1,1,-1,1)
            shift=(4.811,-side*.013,2.8113967,0)
        elif narrow and name in ('FrontLeaf_L','FrontLeaf_R'):
            signs=(1,1,1,1)
            shift=(0,-side*.058,-.0233,0)
        elif name in ('FrontDoor_L','FrontDoor_R'):
            signs=(1,1,1,1)
            shift=(0,-side*.0066,.0033,0)
        else:
            assert orig==b[name],name
            continue
        for i,row in enumerate(orig):
            for j,val in enumerate(row):
                expected=val*signs[i]+(shift[i] if j==3 else 0)
                assert abs(b[name][i][j]-expected)<1e-6,(name,i,j,expected,b[name][i][j])

def motion(name,mode,refit,stance=False,new_tread=False,slide=False,narrow=False):
    m=read(W/f'tests/{name}-{mode}-full.json')
    assert m['sha256']==sha(W/f'models/{name}.blend') and m['nposes']==len(m['samples'])==491
    basefile=W/f'tests/v1c-{mode}-full.json'
    if not basefile.exists():basefile=ROOT/f'production/evidence/h01-v1/tests/v1c-{mode}-full.json'
    old=read(basefile)
    assert old['sha256']==sha(W/'models/v1c.blend') and m['frames']==old['frames']
    front_bounds=0.
    front_floor=0.
    if new_tread:
        # Require the exact recorded front contact bounds at all 491
        # poses as well as comparison to the original wheel envelope.
        samples=[[t['wheels']['Front_'+s+'Tyre'] for s in 'LR'] for t in m['samples']]
        expected=('0caa7176301f0c56200b5f296044c7d5e13ff3279aa58ce553c5fcd59b8791c0' if slide
                  else '624cc9188df00737a408a13cb0ffbc79204fa15ea453b06de79546091f93691c')
        assert digest20(samples)==expected
        for sa,sb in zip(old['samples'],m['samples'],strict=True):
            for side in 'LR':
                left,right=[s['wheels']['Front_'+side+'Tyre'] for s in (sa,sb)]
                front_floor=max(front_floor,abs(left['floor']-right['floor']))
                front_bounds=max(front_bounds,max(abs(x-y) for a,b in zip(left['bounds'],right['bounds'])
                                                    for x,y in zip(a,b)))
        assert front_floor<.000001 and front_bounds<.00015
    effort=[]
    for a,b in zip(old['samples'],m['samples'],strict=True):
        if stance:
            assert refit
            effort.extend(main_pose(a,b,new_tread))
        else:
            for k in ('frame','wheels'):assert a[k]==b[k],(a['frame'],k)
        if refit:front_controls(a['controls'],b['controls'],stance,slide,narrow)
        else:assert a['controls']==b['controls'],a['frame']
    assert not m['contacts'] and not m['findings'],list(m['contacts'])
    if stance:
        return dict(frames=m['nposes'],checked=m['checked'],contacts=0,
                    matched=['V14 nose controls','V20 main stance',*(['V52 nose slide'] if slide else []),*(['V54 long doors'] if narrow else []),'all other inherited controls','wheel bounds','tyre floor samples'],
                    front_tyre_delta=dict(tread49=new_tread,bounds=front_bounds,floor=front_floor),
                    max_error=dict(zip(('matrix','centre','bounds','floor'),[max(col) for col in zip(*effort)])))
    return dict(frames=m['nposes'],checked=m['checked'],contacts=0,matched=['V14 front axes and all original controls' if refit else 'controls','wheel bounds','tyre floor samples'])
# Exact frame-one transforms, including world transforms, for the static
# frame edits in V7 and the controls and art which inherit each frame.
WING_POSE={
    "CTRL_TJ_InnerEdge_L": "ff04867edbb76d198f6361cc94216ba771b5e426c6bfb3262c6fbd71c0b19044",
    "CTRL_TJ_InnerEdge_R": "a82da3953f07a5c9d6ef94c11b328f4d8f7771d06c7ee4b1c0e1795a26f8eb74",
    "CTRL_TJ_OuterEdge_L": "05d24adaac5a6a30c912c83312b2cff97bd44ce651189c2ee08a9bd2b90dd8aa",
    "CTRL_TJ_OuterEdge_R": "02a8a1107e60db999ae5e4f0163081ebdcedf2f31e26d8ceb130cf65226c1d66",
    "FRAME_TJ_InnerEdge_L": "71249abdeb4d7731a8706b32dd2cc5e8e0830d5b0df61d86ee9bb8dea27a0799",
    "FRAME_TJ_InnerEdge_R": "b648a5fa4efaa12d4a13e389885041f4e203eb6aeea83492d75d6379161fb773",
    "FRAME_TJ_OuterEdge_L": "5459ac484c476d2900589ecc7ed4c0f68d4e90bd9b799c90f96a8283bfee3043",
    "FRAME_TJ_OuterEdge_R": "dfe606f724b4afaa6ce1e9725562ebdd222c5b1ea2b8496a13da70cb4009a77d",
    "SM_TJ_InnerEdge_L": "3df57016f55f21a30c02f17eb45fd79bf110ed7e5904b00652846ec5a0ea61f8",
    "SM_TJ_InnerEdge_R": "2b65f98260dab7cffe904cfed1aa36888f4223ad75efa6fcb891a7874926f50b",
    "SM_TJ_OuterEdge_L": "40b72ee10855c4e1771b61eeb4978a589417e91a9853cc39c51a1c3ccac7811c",
    "SM_TJ_OuterEdge_R": "e0c001a847bd8728c61e918c1542327e20127eb884422b69da5d7eb70f978c5d"
}
FRONT_POSE={
    "CTRL_TJ_FrontDoor_L": "b475f47ebeaf057b7c817ecbe0b4122c69f487fa733a1290bf2d604f1e5fb74e",
    "CTRL_TJ_FrontDoor_R": "53c3de6a1f06c5be2cf6b3d982bced1f5dfa9afccd56488800961811ee6591c0",
    "CTRL_TJ_FrontReturn_L": "4c981432cd16e17876d21e06b86efc3fbd7530310c76c299c5d59f629ce1460d",
    "CTRL_TJ_FrontReturn_R": "9c2f9b0175ee7000e083ef04f37062735184e4e1870f7bee4ed7c2038e393025",
    "SM_TJ_FrontDoorEdge_L": "57449660254ce5cb34bae94f94857d09ae2de146ed731a4fb7a4d436e9d25bb6",
    "SM_TJ_FrontDoorEdge_R": "be2770495994409f7ed975f4088f7e22ddff124d63035b7e2d98cfeb539c82db",
    "SM_TJ_FrontDoorInset_L": "57449660254ce5cb34bae94f94857d09ae2de146ed731a4fb7a4d436e9d25bb6",
    "SM_TJ_FrontDoorInset_R": "be2770495994409f7ed975f4088f7e22ddff124d63035b7e2d98cfeb539c82db",
    "SM_TJ_FrontDoor_L": "57449660254ce5cb34bae94f94857d09ae2de146ed731a4fb7a4d436e9d25bb6",
    "SM_TJ_FrontDoor_R": "be2770495994409f7ed975f4088f7e22ddff124d63035b7e2d98cfeb539c82db",
    "SM_TJ_FrontReturn_L": "bd393d65280d2f2f0a0a263b59ccbfcccfdc9640ffaffe787830e86de2a9b688",
    "SM_TJ_FrontReturn_R": "a715e14415fc2479ed869d84da0bf2e3129733aa3b912cd64334b2e2496a9b04",
    "SM_TJ_FrontStep_L": "57449660254ce5cb34bae94f94857d09ae2de146ed731a4fb7a4d436e9d25bb6",
    "SM_TJ_FrontStep_R": "be2770495994409f7ed975f4088f7e22ddff124d63035b7e2d98cfeb539c82db",
    "SM_TJ_V1_ChinDots_L": "91d4a923c63f2a951c4a837435fcd96d65a88b38b4086d228a93d7f68b09026e",
    "SM_TJ_V1_ChinDots_R": "92fe8fe9ac0a69035a30cbe078418b6ce68eea34acdd6f2f1a043864fb39b572"
}

# V19 moves only the six display objects in the optional collection.
# Each side shares one transform across the shell, graphic and wall.
TANK_POSE={'SM_TJ_'+stem+'_'+side:digest for stem in ('TankShell','TankGraphic','TankBlend')
           for side,digest in (
               ('L','c84508104fe4d006ed961d305ee76980ac06920d9997fe8015af27ff04020766'),
               ('R','1a387da0dff216d70c00f057db8b0fbc1da355b60f2663abfa979a7f19c8212a'))}


LEAF_POSE={
    'CTRL_TJ_FrontLeaf_L':'0c55cec711ef37dba0217e3b9e0a0bb70cbed3f2cf7a0b2d102bee9974064f5f',
    'CTRL_TJ_FrontLeaf_R':'73282804db966b55a7722394024202ccc5a6dd898ed9afa85cdecb01ade34843',
    **{'SM_TJ_FrontLeaf'+k+'_'+side:h for k in ('','Edge','Inset') for side,h in (
        ('L','d9530778d0368b161ff326fa3f2a2d0b15fe42d3dec7e0cc589dee6d87576670'),
        ('R','6266a1a0a48cbb20d481d13c888175dd0c04d5dda280967a85342cf22a82761c'))}}

def narrow_bay(model):
    return all(model['transforms'].get(k)==v for k,v in LEAF_POSE.items())


def wing_checks(name,original,parent,candidate,rec):
    changes=delta(original['transforms'],candidate['transforms'])
    def registered(side):
        return any(v[0]=='UV_V7_Registration' for v in candidate['uv']['SM_TJ_Wing_'+side]['layers'])
    moved=registered('L')
    assert moved==registered('R')
    if not moved:
        assert not changes,changes
        return None
    refit='TJ • V14 • Nose lining' in candidate['packed']
    closer='pair_profile' in rec['modules'] or all(parent['transforms'].get(k)==v for k,v in TANK_POSE.items())
    expected=WING_POSE | (FRONT_POSE if refit else {}) | (TANK_POSE if closer else {})
    if 'long_bay' in rec['modules'] or narrow_bay(parent):
        assert narrow_bay(candidate)
        expected.update(LEAF_POSE)
    if candidate['actions']!=original['actions']:
        assert refit and closer
        inherited={n:candidate['transforms'][n]for n in changes if n not in expected}
        assert len(inherited)==100
        assert digest20(inherited)=='99effec4a79ab189a7193e0e7dffbbbc0a5fa0cf628a3f587e5975ec0ba8018e'
        expected.update(inherited)
    assert changes==sorted(expected)
    assert all(candidate['transforms'][k]==v for k,v in expected.items())
    if 'planform' in rec['modules']:
        assert set(delta(parent['transforms'],candidate['transforms']))==set(WING_POSE)
    elif 'pair_profile' in rec['modules']:
        assert rec['modules']==['pair_profile'] and not rec['added']
        assert set(delta(parent['transforms'],candidate['transforms']))==set(TANK_POSE)
        assert set(delta(parent['geometry'],candidate['geometry']))=={'SM_TJ_TankBlend_'+s for s in 'LR'}
        for key in ('materials','face_slots','uv','material_digests','images','packed'):
            assert candidate[key]==parent[key],key
    elif 'stance' in rec['modules']:
        assert len(delta(parent['transforms'],candidate['transforms']))==112
    elif 'long_bay' in rec['modules']:
        assert refit and set(delta(parent['transforms'],candidate['transforms']))==set(LEAF_POSE)
    elif 'return_frame' in rec['modules']:
        assert refit and set(delta(parent['transforms'],candidate['transforms']))==set(FRONT_POSE)
    else:
        assert not delta(parent['transforms'],candidate['transforms'])
    w=read(W/f'tests/{name}-wing.json')
    assert w['sha256']==candidate['source'] and w['source']==sha(Path(__file__).with_name('wing_test.py'))
    assert w['poses']==717 and not w['crossings'] and w['tanks']
    assert w['counts']['fixed_matrix_drift']<1e-5 and w['counts']['largest_return_error']<1e-5
    seats=w.get('cover_seats',{})
    if 'SM_TJ_V8_CoverInner_L' in candidate['objects']:
        assert len(seats)==24 and sum(bool(v) for v in seats.values())==8
        for half in ('Cover','End'):
            for side in 'LR':
                for area in ('Inner','Outer'):
                    n='SM_TJ_V8_'+half+area+'_'+side
                    t=candidate['topology'][n]
                    assert t['islands']==1 and t['nonmanifold_edges']==0 and t['signed_volume']>0
                    assert candidate['uv'][n]['active']
    tank_seats=w.get('tank_seats',{})
    skins=['SM_TJ_TankShell_'+side for side in 'LR']
    if any(uv[0]=='UV_V9Shell' for uv in candidate['uv'][skins[0]]['layers']):
        assert len(tank_seats)==26 and sum(bool(v) for v in tank_seats.values())==14
        for side,n in zip('LR',skins):
            assert candidate['geometry'][n]==original['geometry'][n]
            for stem,count in [('TankGraphic',1),('TankBlend',5)]:
                part='SM_TJ_'+stem+'_'+side
                t=candidate['topology'][part]
                assert t['islands']==count and t['nonmanifold_edges']==0 and t['signed_volume']>0
                assert candidate['uv'][part]['active']
        if 'tank_print' in rec['modules']:
            assert set(delta(parent['geometry'],candidate['geometry']))=={
                'SM_TJ_'+stem+'_'+side for side in 'LR' for stem in ('TankGraphic','TankBlend')}
            assert all(name in candidate['packed'] for name in
                       ('TJ • V9 • Tank finish','TJ • V9 • Tank markings'))
    before=read(W/f'tests/{Path(rec["parent"]).stem}-wing.json')
    assert before['sha256']==parent['source'] and before['selected']==w['selected']
    assert set(w['grille_span_gaps'])=={'L','R'}
    assert all(g['low']>0. for g in w['grille_span_gaps'].values())
    return dict(frames=w['poses'],groups=w['groups'],tests=w['counts'],crossings=0,
                compared=before['sha256'],scope=w['scope'],script=w['source'],transforms=sorted(WING_POSE),
                tank_transforms=sorted(TANK_POSE) if closer else [],
                grille_span_gaps=w['grille_span_gaps'],cover_seats=seats,tank_seats=tank_seats)
def check_images(name,original,parent,b,rec):
    # Some stages replace local artwork on existing maps. Check the
    # previous bytes, revised bytes and existing channel bindings.
    assert not delta(original['packed'],b['packed'])
    replacements={}
    if 'aft_ridge' in rec['modules']:
        assert rec['modules']==['aft_ridge'] and not rec['added']
        replacements={'TJ • V10 • Fin base':('V10-base.png','V55-fairing.png'),
                      'TJ • V29 • Dorsal strip':('V29-spine.png','V55-rise.png')}
    elif 'brake_tabs' in rec['modules']:
        replacements={'TJ • V10 • Brake surround':('V10-quarters.png','V56-tabs.png')}
    elif 'shell_finish' in rec['modules']:
        key='TJ • V9 • Tank finish'
        replacements={key:('V9-shell.png','V58-bands.png')}
        assert rec['modules']==['shell_finish'] and not rec['added']
        assert {k for k in parent if parent[k]!=b[k]}=={
            'file','source','images','material_digests','packed','trees'}
        assert set(parent)==set(b)
        finish=rec['changes']['shell_finish']
        assert b['packed'][key]==finish['digest']
        assert b['image_materials'][key]==finish['hosts'] and len(finish['hosts'])==6
        assert delta(parent['material_digests'],b['material_digests'])==finish['changed']==[
            'M_TJ_V9Cylinder_V1_TankShell','M_TJ_V9Wall_V9_TankScallop','M_TJ_V9_TankCap']
        assert b['packed']['TJ • V9 • Tank markings']==sha(W/'art'/'V9-tank-print.png')
    elif 'wing_satin' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['wing_satin'] and not rec['added']
        assert set(parent)==set(b) and set(delta(parent,b))=={'file','source','images','packed'}
        replacements={'TJ • V8 • Rear wing finish':('V8-rear-wing.png','V59-trailing.png'),
                      'TJ • V17 • Lower wash':('V17-lower-wash.png','V59-fixed.png')}
        for piece in ('trailing','fixed'):
            record=rec['changes']['wing_satin'][piece]
            key=record['image']
            assert b['image_materials'][key]==record['hosts']
            assert b['packed'][key]==record['digest']
            before,after=[np.asarray(Image.open(W/'art'/x),dtype='i') for x in replacements[key]]
            assert before.shape==after.shape
            diff=after-before
            y,x=np.where((diff!=0).any(axis=2))
            assert not diff[:,:,2].any()
            if piece=='trailing':
                assert x.min()>670 and y.min()>640
                assert np.abs(diff[:,:,0]).max()<=12 and np.abs(diff[:,:,1]).max()<=47
                assert np.array_equal(before[:,:,0]>188,after[:,:,0]>188)
            else:
                assert x.max()<827 and y.max()<774
                assert not diff[:,:,0].any() and np.abs(diff[:,:,1]).max()<=29
    elif 'door_tips' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['door_tips'] and not rec['added']
        assert set(b)==set(parent) and set(delta(parent,b))=={
            'file','source','images','packed','trees','material_digests','geometry','topology'}
        parts=['SM_TJ_V05_DoorFairing_'+side for side in 'LR']
        assert delta(parent['geometry'],b['geometry'])==delta(parent['topology'],b['topology'])==parts
        for key in parts:
            q=b['topology'][key]
            assert q['islands']==2 and q['signed_volume']>0. and not q['nonmanifold_edges']
            assert delta(parent['topology'][key],q)==['signed_volume']
        result=rec['changes']['door_tips']
        assert delta(parent['material_digests'],b['material_digests'])==[result['base']]
        replacements={'TJ • V2 • Lower covers':('keel.png','V60-feet.png'),
                      'TJ • V12 • Closed belly':('V12-web.png','V60-tips.png')}
        for field in ('feet','ink'):
            patch=result[field]
            key=patch['image']
            assert patch['hosts']==b['image_materials'][key] and patch['digest']==b['packed'][key]
            i,j=[np.asarray(Image.open(W/'art'/x)) for x in replacements[key]]
            y,x=np.where((i!=j).any(axis=2))
            if field=='feet':
                gap=np.abs(y-960)
                assert np.all(((1794<x)&(x<1828)&(350<gap)&(gap<457)) |
                              ((1904<x)&(x<1938)&(750<gap)&(gap<828)))
            else:
                assert np.min(np.abs(y-564))>421
                assert np.all(((1104<x)&(x<1245)) | ((2099<x)&(x<2208)))
        for side in 'LR':
            assert all(low<-.001 and .01<high<.04 for low,high in result[side])
    elif 'soft_cheeks' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['soft_cheeks'] and not rec['added']
        assert set(b)==set(parent) and set(delta(parent,b))=={
            'file','source','geometry','topology','images','packed'}
        result=rec['changes']['soft_cheeks']
        film=result['film']
        changed=delta(parent['geometry'],b['geometry'])
        assert changed==[q['name'] for q in result['patches']]==['SM_TJ_MainLeaf_L','SM_TJ_MainLeaf_R']
        for key in changed:
            a=parent['topology'][key]
            q=b['topology'][key]
            assert not (set(delta(a,q))-{'signed_volume'})
            assert q['islands']==1 and not q['nonmanifold_edges']
            assert abs(q['signed_volume']-a['signed_volume'])<1.e-8
        assert not (set(delta(parent['topology'],b['topology']))-set(changed))
        key='TJ • V2 • Lower covers'
        assert film['image']==key and film['digest']==b['packed'][key]
        assert film['hosts']==b['image_materials'][key]
        replacements={key:('V60-feet.png','V62-sweep.png')}
        i,j=[np.asarray(Image.open(W/'art'/x),int) for x in replacements[key]]
        diff=j-i
        assert not diff[:,:,[0,2]].any() and diff.min()>=-84 and diff.max()==0
        y,x=np.where(diff[:,:,1]!=0)
        assert 639<x.min()<x.max()<1181 and 266<np.abs(y-960).min()<np.abs(y-960).max()<640
    elif 'door_fleck' in rec['modules']:
        import numpy as np
        from PIL import Image
        key='TJ • V21 • Door finish'
        result=rec['changes']['door_fleck']
        assert rec['modules']==['door_fleck'] and not rec['added']
        assert result['key']==key and result['digest']==b['packed'][key]
        assert b['image_materials'][key]==[result['material']]==['M_TJ_V2Lower_DoorDigits']
        assert set(parent)==set(b) and delta(parent,b)==['file','images','packed','source']
        replacements={key:('V21-main-face.png','V63-rim.png')}
        i,j=[np.asarray(Image.open(W/'art'/x)) for x in replacements[key]]
        assert i.shape==j.shape==(1408,1152,4) and np.array_equal(i[:,:,3],j[:,:,3])
        y,x=np.where((i!=j).any(2))
        assert (x.min(),x.max(),y.min(),y.max())==(45,66,82,1114)
        assert 6800<len(y)<7200
    elif 'slot_inset' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['slot_inset'] and not rec['added']
        result=rec['changes']['slot_inset']
        key='TJ • V38 • Satin'
        assert result['film']['image']==key and result['film']['digest']==b['packed'][key]
        assert b['image_materials'][key]==result['film']['hosts']
        replacements={key:('V38-satin.png','V64-web.png')}
        a,z=[np.asarray(Image.open(W/'art'/x),int) for x in replacements[key]]
        y,x=np.where((z!=a).any(2))
        assert a.shape==z.shape==(1128,2640,3)
        assert 899<x.min()<x.max()<1884 and 383<y.min()<y.max()<746
        assert (z[:,:,0]>=a[:,:,0]).all() and (z[:,:,1]<=a[:,:,1]).all()
        assert set(delta(parent,b))=={'file','source','images','packed','trees','geometry','materials',
                                     'material_digests','emission','face_slots','topology','uv'}
        skin,decals=parts=['SM_TJ_V1_CentreSkin','SM_TJ_V1_LowerSlots']
        for k in ('geometry','topology','uv','face_slots'):
            assert delta(parent[k],b[k])==parts
        assert delta(parent['materials'],b['materials'])==[skin]
        assert b['materials'][skin]==parent['materials'][skin]+[
            ['DATA','M_TJ_V12_ApertureRim'],['DATA','M_TJ_V64_Inset']]
        for k in ('trees','emission','material_digests'):
            label='M_TJ_V64_Inset'
            if k!='material_digests':label='materials/'+label+'/node_tree'
            assert not delta(parent[k],b[k]) and set(b[k])-set(parent[k])=={label}
        sample=read(W/f'tests/{name}-fixed64.json')
        assert sample['sha256']==b['source'] and sample['predecessor']==parent['source']
        assert sample['preserved_faces']==502 and sample['replaced']==16
        assert sample['min_remaining']>.00032 and sample['samples']==2916
        assert sample['max_unchanged_normal_error']<.00052
        assert result['bands']==[220,360,360,172]
        assert result['stations']==[-1.439,-1.3576,-1.2762,-1.1954]
        panel=b['topology'][skin]
        assert panel['islands']==1 and not panel['nonmanifold_edges'] and panel['triangles']==2116
        assert 0<parent['topology'][skin]['signed_volume']-panel['signed_volume']<.00008
        assert b['topology'][decals]['vertices']==223
        assert b['topology'][decals]['islands']==parent['topology'][decals]['islands']-8
        assert b['topology'][decals]['boundary_edges']==188
        for part in parts:
            for k in ('zero_length_edges','zero_area_faces','isolated_vertices','multi_face_edges',
                      'wire_edges','inconsistent_winding'):
                assert not b['topology'][part][k]
    elif 'keel_replace' in rec['modules']:
        import numpy as np
        from PIL import Image
        result=rec['changes']['keel_replace']
        key='TJ • V22 • Keel finish'
        assert rec['modules']==['keel_replace'] and not rec['added']
        assert result['key']==key and result['digest']==b['packed'][key]
        assert b['image_materials'][key]==[result['material']]==['M_TJ_V10Quarter_V6_Airframe']
        assert set(parent)==set(b) and delta(parent,b)==['file','images','packed','source']
        replacements={key:('V22-keel.png','V65-patina.png')}
        a,c=[np.asarray(Image.open(W/'art'/x)) for x in replacements[key]]
        assert a.shape==c.shape==(2304,3072,4) and np.array_equal(a[:,:,3],c[:,:,3])
        y,x=np.where((a!=c).any(2))
        assert 670<x.min()<x.max()<2245 and 517<y.min()<y.max()<1776
        assert (a[y,x,3]==255).all() and 57000<len(y)<60000
        # Leave the raised profile of the two tapered points unchanged.
        assert np.array_equal(a[930:1374,1852:2010,2],c[930:1374,1852:2010,2])
    elif 'cone_touch' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['cone_touch'] and not rec['added']
        result=rec['changes']['cone_touch']
        key='TJ • V25 • Cone finish'
        assert result['key']==key and result['digest']==b['packed'][key]
        assert b['image_materials'][key]==[result['material']]==['M_TJ_V25_PaleNose']
        assert set(parent)==set(b) and set(delta(parent,b))=={
            'file','images','packed','source','material_digests','trees'}
        mat='M_TJ_V2_KeelOchre'
        assert delta(parent['material_digests'],b['material_digests'])==[mat]==[result['warm']]
        assert delta(parent['trees'],b['trees'])==['materials/'+mat+'/node_tree']
        replacements={key:('V25-cone.png','V66-chalk.png')}
        a,z=[np.asarray(Image.open(W/'art'/x),int) for x in replacements[key]]
        diff=z-a
        assert a.shape==z.shape==(2048,2048,4) and not diff[:,:,2:].any()
        assert not diff[340:1708].any() and not diff[:,1522:].any()
        assert diff.min()>=-29 and diff.max()<=23
        assert np.abs(diff[0]-diff[-1]).max()<=1
    elif 'panel_lustre' in rec['modules']:
        import numpy as np
        from PIL import Image
        form=rec['changes']['panel_lustre']['form']
        film=rec['changes']['panel_lustre']['film']
        key='TJ • V22 • Keel finish'
        obj='SM_TJ_V67_BellyTrim'
        assert rec['modules']==['panel_lustre'] and rec['added']==[obj]==[form['name']]
        assert film['key']==key and film['digest']==b['packed'][key]
        assert b['image_materials'][key]==[film['material']]==['M_TJ_V10Quarter_V6_Airframe']
        fields={'face_slots','geometry','materials','objects','topology','transforms','uv','visibility'}
        assert set(delta(parent,b))==fields|{'file','source','images','packed','scene'}
        for field in fields:
            assert set(parent[field])|{obj}==set(b[field]) and not delta(parent[field],b[field])
        assert form['verts']==b['topology'][obj]['vertices']==528
        assert b['topology'][obj]['islands']==3 and b['topology'][obj]['triangles']==1044
        assert b['materials'][obj]==[['DATA',n] for n in form['slots']]
        assert b['objects'][obj]['parent']==b['objects']['SM_TJ_Body']['parent']=='TJ • Root'
        seats=read(W/f'tests/{name}-seat67.json')
        assert seats['sha256']==b['source'] and set(seats['seats'])=={'1','261','337','514'}
        assert all(len(r)==3 and min(r)>0 for r in seats['seats'].values())
        replacements={key:('V65-patina.png','V67-fields.png')}
        a,c=[np.asarray(Image.open(W/'art'/x)) for x in replacements[key]]
        assert a.shape==c.shape==(2304,3072,4) and np.array_equal(a[:,:,3],c[:,:,3])
        y,x=np.where((a!=c).any(2))
        assert 680<x.min()<x.max()<1030 and 549<y.min()<y.max()<1800
        assert not ((y>907)&(y<1410)).any() and (a[y,x,3]==255).all()
    elif 'hood_profile' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['hood_profile','hood_paint'] and not rec['added']
        replacements={'TJ • V6 • Shoulder marks':('V6-shoulder.png','V68-numbers.png'),
                      'TJ • V10 • Brake surround':('V56-tabs.png','V68-step.png')}
        for key,(old,new) in replacements.items():
            assert rec['changes']['hood_paint'][key]==b['packed'][key]
            assert b['image_materials'][key]==['M_TJ_V10Quarter_V6_Airframe']
            a,c=(np.asarray(Image.open(W/'art'/x)) for x in (old,new))
            assert a.shape==c.shape
            y,x=np.where((a!=c).any(2))
            if key.startswith('TJ • V6'):
                assert 1525<=x.min()<x.max()<1670 and np.all((260<y%512)&(y%512<425))
            else:
                assert 600<x.min()<x.max()<1010 and np.all((304<y%1024)&(y%1024<694))
                # The light rub may run over the circular mark, but its
                # outline must not be shifted with the change at the seam.
                disc=a[1467:1644,520:642].astype(int)-c[1467:1644,520:642]
                assert np.max(np.abs(disc))<=4
        assert set(delta(parent,b))=={'face_slots','file','geometry','images','material_digests',
                                      'packed','source','topology','trees'}
        assert delta(parent['material_digests'],b['material_digests'])==['M_TJ_V6_HoodLip']
        assert delta(parent['trees'],b['trees'])==['materials/M_TJ_V6_HoodLip/node_tree']
        parts=['SM_TJ_BackInlet_'+side for side in 'LR']
        for field in ('face_slots','geometry','topology'):
            assert delta(parent[field],b[field])==parts
        for part in parts:
            top=b['topology'][part]
            assert delta(parent['topology'][part],top)==['signed_volume']
            assert top['islands']==1 and top['signed_volume']>0
            assert top['vertices']==rec['changes']['hood_profile'][part[-1]]['vertices']==332
            assert top['triangles']==660 and not top['nonmanifold_edges']
    elif 'crown_shape' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['crown_shape'] and not rec['added']
        result=rec['changes']['crown_shape']
        key='TJ • V29 • Dorsal strip'
        assert b['packed'][key]==result['digest']
        assert b['image_materials'][key]==['M_TJ_V29Spine_Airframe']
        replacements={key:('V55-rise.png','V69-spine.png')}
        a,c=(np.asarray(Image.open(W/'art'/x)) for x in replacements[key])
        assert a.shape==c.shape==(1024,4096,3)
        y,x=np.where((a!=c).any(2))
        assert 60<x.min()<x.max()<1550 and 23<y.min()<y.max()<1000
        assert set(delta(parent,b))=={'file','source','images','packed','material_digests',
                                     'geometry','trees','topology'}
        brow='SM_TJ_V6_Scoop_Brow'
        assert delta(parent['geometry'],b['geometry'])==['SM_TJ_Spine',brow]
        assert delta(parent['topology'],b['topology'])==[brow]
        t=b['topology'][brow]
        assert delta(parent['topology'][brow],t)==['signed_volume']
        assert t['signed_volume']>0 and t['triangles']==624 and t['islands']==1
        assert not t['nonmanifold_edges'] and result['moved']==242
        mats=['M_TJ_V6_Scoop_'+n for n in ('Brow','Roll')]
        assert delta(parent['material_digests'],b['material_digests'])==mats
        assert delta(parent['trees'],b['trees'])==['materials/'+m+'/node_tree' for m in mats]
        norms=result['normals']
        assert norms['corners']==576 and norms['off_patch']<.0002 and norms['largest']<.074
    elif 'wall_edge' in rec['modules']:
        assert rec['modules']==['wall_edge'] and not rec['added']
        result=rec['changes']['wall_edge']
        assert result['moved']==316
        assert set(delta(parent,b))=={'file','source','geometry','topology','material_digests','trees'}
        parts=['SM_TJ_TankBlend_'+s for s in 'LR']
        assert delta(parent['geometry'],b['geometry'])==delta(parent['topology'],b['topology'])==parts
        for k in parts:
            t=b['topology'][k]
            assert delta(parent['topology'][k],t)==['signed_volume']
            assert t['signed_volume']>0 and t['islands']==5 and t['triangles']==2220
            assert not t['nonmanifold_edges'] and not t['zero_area_faces']
        mats=sorted(result['tones'])
        assert set(mats)=={'M_TJ_V9Wall_V9_'+k for k in ('TankWall','TankReturn','BackPatch')}|{'M_TJ_V9_TankShadow'}
        assert delta(parent['material_digests'],b['material_digests'])==mats
        assert delta(parent['trees'],b['trees'])==['materials/'+k+'/node_tree' for k in mats]
    elif 'side_trim' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['side_trim'] and not rec['added']
        result=rec['changes']['side_trim']
        assert result['moved']==364 and result['loops']==1560
        assert set(delta(parent,b))=={'file','source','images','packed','geometry','topology',
                                     'material_digests','trees','uv'}
        parts=['SM_TJ_TankBlend_'+s for s in 'LR']
        assert delta(parent['geometry'],b['geometry'])==delta(parent['topology'],b['topology'])==parts
        assert delta(parent['uv'],b['uv'])==parts
        for k in parts:
            t=b['topology'][k]
            assert delta(parent['topology'][k],t)==['signed_volume']
            assert t['signed_volume']>0 and t['islands']==5 and t['triangles']==2220
            assert not t['nonmanifold_edges'] and not t['zero_area_faces']
            left,right=parent['uv'][k]['layers'],b['uv'][k]['layers']
            assert len(left)==len(right)==2 and left[0]==right[0]
            assert left[1][0]==right[1][0]=='UV_V9Shell'
        mat='M_TJ_V9Wall_V9_TankScallop'
        assert delta(parent['material_digests'],b['material_digests'])==[mat]
        assert delta(parent['trees'],b['trees'])==['materials/'+mat+'/node_tree']
        key='TJ • V9 • Tank finish'
        replacements={key:('V58-bands.png','V71-strip.png')}
        finish=result['finish']
        assert b['packed'][key]==finish['digest']
        assert b['image_materials'][key]==finish['hosts'] and len(finish['hosts'])==6
        assert b['packed']['TJ • V9 • Tank markings']==sha(W/'art'/'V9-tank-print.png')
        a,c=[np.array(Image.open(W/'art'/f)) for f in replacements[key]]
        assert a.shape==c.shape==(1664,3072,3)
        y,x=np.where((a!=c).any(2))
        assert 1468<y.min()<y.max()<1576 and 888<x.min()<x.max()<2769
        assert ((x<1422)|(x>2235)).all()
    elif 'root_wash' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['root_wash'] and not rec['added']
        assert set(delta(parent,b))=={'file','image_materials','images','material_digests',
                                     'packed','source','trees','uv'}
        record=rec['changes']['root_wash']
        points='TJ • V73 • Wing points'
        assert set(b['packed'])-set(parent['packed'])=={points}
        assert b['packed'][points]==record['pins']['digest']==sha(W/'art'/'V73-pins.png')
        assert b['images'][points]==['FILE','//Textures/Exterior/V73-pins.png','Non-Color','STRAIGHT',1]
        mat='M_TJ_V1_SkinFastener'
        assert delta(parent['material_digests'],b['material_digests'])==[mat]
        assert delta(parent['trees'],b['trees'])==['materials/'+mat+'/node_tree']
        assert not delta(parent['image_materials'],b['image_materials'])
        parts=['SM_TJ_V1_SkinWing_'+s for s in 'LR']
        assert delta(parent['uv'],b['uv'])==parts
        for k in parts:
            q=b['uv'][k]
            assert q['active']==parent['uv'][k]['active']=='UV_Base'
            assert q['layers'][:-1]==parent['uv'][k]['layers']
            assert q['layers'][-1][:2]==['UV_V73Detail',False]
        replacements={
            'TJ • V15 • Wing covers':('V15-wing-detail.png','V73-dabs.png'),
            'TJ • V15 • Wing wash':('V15-wing-colour.png','V73-wash.png'),
            'TJ • V15 • Wing markings':('V15-wing-register.png','V73-fade.png')}
        for info in record['maps']:
            key=info['key']
            assert replacements[key]==(info['source'],info['file'])
            assert info['digest']==b['packed'][key]
            a,c=[np.array(Image.open(W/'art'/f)) for f in replacements[key]]
            assert a.shape==c.shape
            y,x=np.where((a!=c).any(2))
            rows=2048 if a.shape[1]==4096 else 832
            u=-4.18+(x+.5)*6.976/a.shape[1]
            v=.63+((y%rows)+.5)*3.52/rows
            assert -3.30<u.min()<u.max()<-.70
            assert .82<v.min()<v.max()<1.55
            if key.endswith('markings'):
                assert (a[:,:,1:]==c[:,:,1:]).all()
                assert (a[:,:,0]>=c[:,:,0]).all()
                rule=np.interp(u,[-3.72,-2.35,-1.08,.05],[1.054,1.099,1.139,1.183])
                assert abs(v-rule).max()<.019
    elif 'dorsal_edge' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['dorsal_edge'] and not rec['added']
        assert set(delta(parent,b))=={'file','source','images','packed'}
        result=rec['changes']['dorsal_edge']
        pkey='TJ • V29 • Dorsal strip'
        skey='TJ • V10 • Brake surround'
        replacements={pkey:('V69-spine.png','V76-edge.png'),
                      skey:('V68-step.png','V76-shoulder.png')}
        for key,code,object_name,surface in [
                 (pkey,'top','Spine','V29Spine_Airframe'),
                 (skey,'sill','Body','V10Quarter_V6_Airframe')]:
            record=result[code]
            assert record['host']=='SM_TJ_'+object_name and record['image']==key
            assert record['digest']==b['packed'][key]
            assert b['image_materials'][key]==['M_TJ_'+surface]
            a,c=(np.asarray(Image.open(W/'art'/k)) for k in replacements[key])
            assert a.shape==c.shape==(1024 if key==pkey else 2048,4096,3)
            y,x=np.where((a!=c).any(2))
            assert len(y)>50000 and y.min()<a.shape[0]//2<y.max()
            if key==pkey:
                assert 57<x.min()<x.max()<1193
                assert np.all(np.minimum(y,1023-y)<132)
            else:
                assert 165<x.min()<x.max()<1557
                assert np.all((y%1024>=12)&(y%1024<108))
    elif 'dorsal_line' in rec['modules']:
        import numpy as np
        from PIL import Image
        assert rec['modules']==['dorsal_line'] and not rec['added']
        assert set(delta(parent,b))=={'file','source','images','packed'}
        key='TJ • V29 • Dorsal strip'
        info=rec['changes']['dorsal_line']
        assert b['packed'][key]==info['digest'] and info['host']=='SM_TJ_Spine'
        assert b['image_materials'][key]==['M_TJ_V29Spine_Airframe']
        replacements={key:('V76-edge.png','V78-cross.png')}
        a,c=(np.asarray(Image.open(W/'art'/k)) for k in replacements[key])
        assert a.shape==c.shape==(1024,4096,3)
        y,x=np.where((a!=c).any(2))
        assert 41000<len(y)<54000 and 52<x.min()<x.max()<686
        assert sum((x>188)&(x<228))>8500 and sum(x<68)>10000
    elif 'door_crowns' in rec['modules']:
        assert rec['modules']==['door_crowns'] and not rec['added']
        assert set(b)==set(parent) and set(delta(parent,b))=={'file','source','geometry','topology'}
        parts=['SM_TJ_V05_DoorFairing_'+side for side in 'LR']
        assert delta(parent['geometry'],b['geometry'])==delta(parent['topology'],b['topology'])==parts
        for key in parts:
            q=b['topology'][key]
            assert q['islands']==2 and not q['nonmanifold_edges']
            assert delta(parent['topology'][key],q)==['signed_volume']
            assert 0.<q['signed_volume']<parent['topology'][key]['signed_volume']
            inner,outer=rec['changes']['door_crowns'][key[-1]]
            assert inner[0]<outer[0]<outer[1]<inner[1]
            assert -.6<inner[1]<-.59 and -.66<outer[1]<-.65
    elif 'cap_profile' in rec['modules']:
        assert rec['modules']==['cap_profile','cap_turn'] and not rec['added']
        assert set(b)==set(parent) and set(delta(parent,b))=={'file','source','geometry','topology','uv','face_slots'}
        halves=['SM_TJ_V1_ChuteClosed_'+s for s in 'LR']
        for part in ('geometry','topology','uv','face_slots'):
            assert delta(parent[part],b[part])==halves
        changes=rec['changes']['cap_profile']
        assert changes['L']['profile']==changes['R']['profile']
        for key in halves:
            q=b['topology'][key]
            start=parent['topology'][key]
            assert q['vertices']==start['vertices']+136 and q['triangles']==start['triangles']+272
            assert q['polygons']==start['polygons']+136 and not q['inconsistent_winding']
            assert not q['zero_length_edges'] and not q['zero_area_faces']
            assert [layer[0] for layer in b['uv'][key]['layers']]==['UV_Base','UV_V11End']
            assert rec['changes']['cap_turn'][key[-1]]==dict(loops=4,vertices=q['vertices'])
            assert q['islands']==1 and not q['nonmanifold_edges'] and q['signed_volume']>0
            v=changes[key[-1]]
            assert v['fixed_rim_and_top']==362 and .029<v['largest']<.030
            assert .036<v['profile'][0]<.037 and v['profile'][-1]==.103
        sill=read(W/'tests'/(rec['tag']+'-sill.json'))
        assert sill['source']==b['source'] and sill['script']==sha(Path(__file__).with_name('sill_check.py'))
        assert set(halves)<=set(sill['separate']) and not sill['review']
        assert not any(sill['separate'].values()) and not any(sill['self_hits'].values())
    if replacements:
        additions={'TJ • V73 • Wing points'} if 'root_wash' in rec['modules'] else set()
        assert set(b['packed'])==set(parent['packed'])|additions
        assert sorted(replacements)==delta(parent['images'],b['images'])
        for key,(source,revised) in replacements.items():
            assert parent['packed'][key]==sha(W/'art'/source)
            assert b['packed'][key]==sha(W/'art'/revised)
            assert parent['images'][key][1]=='//Textures/Exterior/'+source
    assert delta(parent['packed'],b['packed'])==sorted(replacements)
    expected={k:list(v) for k,v in original['images'].items()}
    bindings={}
    if 'TJ • V10 • Brake skins' in b['packed']:
        actual=b
        if 'image_materials' not in b:
            actual=read(W/f'tests/{name}-bindings-audit.json')
            assert actual['source']==b['source']
            for k in ('images','packed','materials','material_digests'):
                assert actual[k]==b[k],k
        use=actual['image_materials']
        slot=lambda key:b['materials']['SM_TJ_'+key][0][1]
        labels=sorted([slot('Spine'),slot('Body'),slot('AirBrake_L'),slot('FinBase')])
        assert len(set(labels))==4 and slot('AirBrake_R')==slot('AirBrake_L')
        if 'aft_marks' in rec['modules']:
            assert labels==sorted(['M_TJ_Airframe','M_TJ_V10Base_Airframe',
                                   'M_TJ_V10Plate_Airframe','M_TJ_V10Quarter_V6_Airframe'])
            assert set(b['packed'])-set(parent['packed'])=={
                'TJ • V10 • '+v for v in ('Brake skins','Brake surround','Fin base','Shoulder finish')}
            assert delta(parent['geometry'],b['geometry'])==['SM_TJ_AftJoin']
        for k in ('Deck • LA-5097','Fuselage sheen','V04 • Fuselage',
                  'V05 • Deck relief','V05 • Fuselage relief','V06 Aft skin'):
            image='TJ • '+k
            assert expected[image][-1]==2 and use[image]==labels
            expected[image][-1]=4
            bindings[image]=labels
        for k,label in [('Brake skins','AirBrake_L'),('Brake surround','Body'),
                        ('Shoulder finish','Body'),('Fin base','FinBase')]:
            image='TJ • V10 • '+k
            assert use[image]==[slot(label)] and b['images'][image][-1]==1
            bindings[image]=use[image]
        if 'TJ • V11 • Fin coat' in b['packed']:
            def links(label,names):
                image='TJ • '+label
                assert len(names)==len(set(names))
                assert use[image]==sorted(names) and b['images'][image][-1]==len(names)
                bindings[image]=use[image]
            assert all(slot('V1_Chute'+state+'_'+side)==slot('V1_ChuteClosed_L')
                       for side in 'LR' for state in ('Open','Closed'))
            for label in ('V11 • Fin coat','Fin sheen','V05 • Fin relief','V20 • Fin'):
                links(label,[slot('Fin'),slot('FinRear')])
            links('V11 • End paint',[slot('FinBase'),slot('V1_ChuteClosed_L')])
            if 'fin_coat' in rec['modules']:
                assert set(b['packed'])-set(parent['packed'])=={'TJ • V11 • Fin coat','TJ • V11 • End paint'}
            if 'TJ • V12 • Closed belly' in b['packed']:
                links('V12 • Closed belly',[slot('V1_CentreSkin')])
                links('V2 • Lower covers',[slot('MainDoor_L'),slot('MainLeaf_L')])
                links('Covers • LA-5097',[slot('MainDoor_L')])
                links('V05 Cover relief',[slot('MainDoor_L')])
                for side in 'LR':
                    assert slot('MainDoor_'+side)==slot('MainDoor_L')
                    assert slot('V05_DoorFairing_'+side)==slot('V1_CentreSkin')
                for key in ('V1_CentreSkin','V05_DoorFairing_L','V05_DoorFairing_R'):
                    assert any(q[0]=='UV_V12Web' for q in b['uv']['SM_TJ_'+key]['layers'])
                if 'door_profile' in rec['modules']:
                    assert set(b['packed'])-set(parent['packed'])=={'TJ • V12 • Closed belly'}
                    assert rec['added']==['SM_TJ_V12_CentreHeads']
                    heads=b['topology'][rec['added'][0]]
                    assert heads['islands']==8 and heads['nonmanifold_edges']==0 and heads['signed_volume']>0
                if 'TJ • V13 • Chin coat' in b['packed']:
                    links('V13 • Chin coat',[slot('FrontDoor_L'),slot('FrontLeaf_L')])
                    for part in ('FrontDoor','FrontLeaf','FrontShoulder','FrontReturn'):
                        for side in 'LR':
                            key=part+'_'+side
                            source=('FrontDoor_L' if part=='FrontDoor' else 'FrontLeaf_L')
                            assert slot(key)==slot(source)
                            assert any(q[0]=='UV_V13Chin' for q in b['uv']['SM_TJ_'+key]['layers'])
                    if 'chin_breaks' in rec['modules']:
                        assert set(b['packed'])-set(parent['packed'])=={'TJ • V13 • Chin coat'}
                        assert not rec['added']
                        for side in 'LR':
                            key='SM_TJ_V1_ChinDots_'+side
                            assert b['topology'][key]['islands']==5
                            assert b['objects'][key]['parent']=='SM_TJ_FrontDoor_'+side
    if 'TJ • V14 • Nose lining' in b['packed']:
        left,right=[b['materials']['SM_TJ_FrontDoorInset_'+s] for s in 'LR']
        assert left[0]==right[0]==right[1]==['DATA','M_TJ_Lining']
        assert left[1]==['DATA','M_TJ_V14Lining_Lining']
        links('V14 • Nose lining',[left[1][1]])
        tab='SM_TJ_FrontBrace'
        detailed='brace_clip' in rec['modules'] or parent['topology'][tab]['islands']==14
        assert b['topology'][tab]['islands']==(14 if detailed else 12)
        if 'nose_lining' in rec['modules']:
            assert set(b['packed'])-set(parent['packed'])=={'TJ • V14 • Nose lining'}
            assert not rec['added'] and 'return_frame' in rec['modules']
    if 'TJ • V15 • Wing wash' in b['packed']:
        paint=('Wing wash','Wing markings','Wing covers')
        for name15 in paint:
            links('V15 • '+name15,[slot('Wing_L')])
        for side in 'LR':
            key='SM_TJ_Wing_'+side
            assert b['materials'][key][0]==['OBJECT','M_TJ_V1_SkinWingPrint']
            assert {'UV_V15_Field','UV_V15_Detail'}<={q[0] for q in b['uv'][key]['layers']}
            topo=b['topology'][key]
            assert topo['islands']==1 and topo['nonmanifold_edges']==0
            assert topo['signed_volume']>0 and not topo['inconsistent_winding']
        if 'upper_finish' in rec['modules']:
            assert set(b['packed'])-set(parent['packed'])=={'TJ • V15 • '+v for v in paint}
            assert not rec['added'] and rec['modules']==['step_ink','root_blend','upper_finish']
            assert set(delta(parent['geometry'],b['geometry']))=={
                'SM_TJ_'+obj+s for obj in ('Wing_','V1_SkinWing_') for s in 'LR'}
    if 'TJ • V16 • Swept edge' in b['packed']:
        links('V16 • Swept edge',[slot('Wing_L')])
        for side in 'LR':
            layers=b['uv']['SM_TJ_Wing_'+side]['layers']
            assert len(layers)==8 and layers[-1][0]=='UV_V16_Band'
        if 'swept' in rec['modules']:
            assert rec['modules']==['swept','strip_ink'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={'TJ • V16 • Swept edge'}
            assert set(delta(parent['geometry'],b['geometry']))=={
                'SM_TJ_'+obj+'_'+s for s in 'LR' for obj in (
                    'Wing','LeadingJoint1','LeadingJoint15','LeadingBreak16','LeadingBreak24')}
            assert delta(parent['material_digests'],b['material_digests'])==[slot('Wing_L')]
    if 'TJ • V17 • Lower wash' in b['packed']:
        coats=('Lower wash','Lower markings','Lower details')
        for coat in coats:links('V17 • '+coat,[slot('Wing_L')])
        if 'under_finish' in rec['modules']:
            assert rec['modules']==['under_finish'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={'TJ • V17 • '+v for v in coats}
            assert delta(parent['material_digests'],b['material_digests'])==[slot('Wing_L')]
            for key in ('geometry','uv','materials','transforms'):
                assert not delta(parent[key],b[key]),key
    if 'TJ • V18 • Fairing finish' in b['packed']:
        links('V18 • Fairing finish',[slot('V8_CoverInner_L')])
        assert b['images']['TJ • V18 • Fairing finish'][2:]==['Non-Color','CHANNEL_PACKED',1]
        if 'cover_shape' in rec['modules']:
            assert rec['modules']==['cover_shape','cover_satin'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={'TJ • V18 • Fairing finish'}
            covers={p:{'SM_TJ_V8_'+p+part+'_'+s for part in ('Inner','Outer') for s in 'LR'}
                    for p in ('Cover','End')}
            assert set(delta(parent['geometry'],b['geometry']))==covers['Cover']|covers['End']
            assert set(delta(parent['uv'],b['uv']))==covers['Cover']
            assert set(delta(parent['material_digests'],b['material_digests']))=={
                'M_TJ_V8_InsideBand',slot('V8_CoverInner_L'),slot('V8_EndInner_L')}
            for k in ('materials','face_slots','transforms'):
                assert not delta(parent[k],b[k]),k
    if 'TJ • V21 • Door finish' in b['packed']:
        name21='TJ • V21 • Door finish'
        links('V21 • Door finish',[slot('MainDoor_L')])
        assert b['images'][name21][2:]==['Non-Color','CHANNEL_PACKED',1]
        if 'door_print' in rec['modules']:
            assert rec['modules']==['door_corner','gear_cast','door_print'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={name21}
            assert b['packed'][name21]==sha(W/'art/V21-main-face.png')
            faces={'SM_TJ_MainDoor_'+s for s in 'LR'}
            assert set(delta(parent['uv'],b['uv']))==faces
            for key in faces:
                old=parent['uv'][key]['layers']
                new=b['uv'][key]['layers']
                assert len(new)==4 and old[0]==new[0] and old[2]==new[2]
                assert old[1][0]==new[1][0]=='UV_Covers' and new[3][0]=='UV_V21_Rim'
            parts={'SM_TJ_Main'+which+end+'_'+sd
                   for which in ('Door','Leaf')for end in ('','Inset','Edge')for sd in 'LR'}
            assert set(delta(parent['geometry'],b['geometry']))==parts
            for k in ('materials','face_slots','transforms'):
                assert parent[k]==b[k],k
            assert set(delta(parent['material_digests'],b['material_digests']))=={
                slot('MainDoor_L'),*['M_TJ_V4_'+n for n in ('Enamel','Nickel','LegCast','Wash')]}
    if 'TJ • V22 • Keel finish' in b['packed']:
        note='TJ • V22 • Keel finish'
        links('V22 • Keel finish',[slot('Body')])
        assert b['images'][note][2:]==['Non-Color','CHANNEL_PACKED',1]
        if 'keel_coat' in rec['modules']:
            assert rec['modules']==['keel_coat'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={note}
            assert b['packed'][note]==sha(W/'art/V22-keel.png')
            assert delta(parent['uv'],b['uv'])==['SM_TJ_Body']
            assert b['uv']['SM_TJ_Body']['layers'][:-1]==parent['uv']['SM_TJ_Body']['layers']
            assert b['uv']['SM_TJ_Body']['layers'][-1][0]=='UV_V22_Keel'
            assert delta(parent['material_digests'],b['material_digests'])==[slot('Body')]
            for k in ('geometry','materials','face_slots','transforms','actions'):
                assert parent[k]==b[k],k
    if 'TJ • V25 • Cone finish' in b['packed']:
        note='TJ • V25 • Cone finish'
        links('V25 • Cone finish',[slot('Nose')])
        assert b['images'][note][2:]==['Non-Color','CHANNEL_PACKED',1]
        assert [n for n,mats in b['materials'].items()
                if slot('Nose') in [pair[1] for pair in mats]]==['SM_TJ_Nose']
        if 'cone_coat' in rec['modules']:
            assert rec['modules']==['cone_coat'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={note}
            assert b['packed'][note]==sha(W/'art/V25-cone.png')
            for key in ('uv','materials'):
                assert delta(parent[key],b[key])==['SM_TJ_Nose']
            old=parent['uv']['SM_TJ_Nose']
            new=b['uv']['SM_TJ_Nose']
            assert new['active']==old['active'] and new['layers'][:-1]==old['layers']
            assert new['layers'][-1][0]=='UV_V25_Cone'
            assert not delta(parent['material_digests'],b['material_digests'])
            assert set(b['material_digests'])-set(parent['material_digests'])=={slot('Nose')}
            for k in ('geometry','face_slots','transforms','actions','topology'):
                assert parent[k]==b[k],k
    if 'TJ • V27 • Ventral strip' in b['packed']:
        note='TJ • V27 • Ventral strip'
        links('V27 • Ventral strip',[slot('Body')])
        assert b['images'][note][2:]==['Non-Color','CHANNEL_PACKED',1]
        if 'lower_strip' in rec['modules']:
            assert rec['modules']==['lower_strip','lower_finish']
            assert rec['added']==['SM_TJ_V27_FloorMarks']
            assert set(b['packed'])-set(parent['packed'])=={note}
            assert b['packed'][note]==sha(W/'art/V27-lower.png')
            assert delta(parent['material_digests'],b['material_digests'])==[slot('Body')]
            assert rec['changes']['lower_finish']['channel']=='UV_V22_Keel'
            base=['SM_TJ_Lower'+k for k in ('Amber','Bezel','Glass')]
            for k in ('materials','geometry','face_slots','uv','topology'):
                assert delta(parent[k],b[k])==base,k
            for obj,parts in zip(base+rec['added'],(1,1,3,6),strict=True):
                shape=b['topology'][obj]
                assert not shape['nonmanifold_edges'] and shape['islands']==parts
                assert shape['signed_volume']>0. and b['uv'][obj]['active']=='UV_Base'
                assert b['objects'][obj]['parent']=='TJ • Root'
            assert not delta(parent['transforms'],b['transforms'])
            assert not delta(parent['visibility'],b['visibility'])
    if 'TJ • V32 • Lower flanks' in b['packed']:
        flank='TJ • V32 • Lower flanks'
        edge='TJ • V32 • Root boundary'
        assert slot('Wing_L')==slot('Wing_R')
        links('V32 • Lower flanks',[slot('Body')])
        links('V32 • Root boundary',[slot('Wing_L')])
        for key in (flank,edge):
            assert b['images'][key][2:]==['Non-Color','CHANNEL_PACKED',1]
        if 'aft_pockets' in rec['modules']:
            assert rec['modules']==['aft_flank','aft_pockets','aft_rule'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={flank,edge}
            assert b['packed'][flank]==sha(W/'art/V32-flank.png')
            assert b['packed'][edge]==sha(W/'art/V32-return.png')
            assert set(delta(parent['material_digests'],b['material_digests']))=={slot('Wing_R'),slot('Body')}
            body='SM_TJ_Body'
            wings=['SM_TJ_Wing_'+s for s in 'LR']
            for k in ('geometry','topology','face_slots','materials'):
                assert delta(parent[k],b[k])==[body],k
            assert delta(parent['uv'],b['uv'])==[body,*wings]
            assert b['materials'][body]==parent['materials'][body]+[
                ['DATA','M_TJ_V6_Scoop_Inside'],['DATA','M_TJ_V1_LowerLiner']]
            assert b['uv'][body]['layers'][-1][0]=='UV_V32_Flanks'
            for n in wings:
                before=parent['uv'][n]['layers']
                after=b['uv'][n]['layers']
                assert len(before)==len(after)==8
                assert [u[0] for u,v in zip(before,after,strict=True) if u!=v]==['UV_V7_Registration']
                assert rec['changes']['aft_rule']['corners'][n[-1]]==[52,66,81,98]
            topo=b['topology'][body]
            assert topo['boundary_edges']==parent['topology'][body]['boundary_edges']==126
            assert topo['islands']==1 and topo['nonmanifold_edges']==126
            assert topo['triangles']==parent['topology'][body]['triangles']+168
            patch=read(W/f'tests/{name}-flank.json')
            assert patch['script']==sha(Path(__file__).with_name('flank_check.py'))
            assert patch['saved']==b['source'] and patch['parent']==parent['source']
            assert patch['kept']==1878 and patch['prior_vertices']==1991
            assert patch['normal_error']<.0004 and patch['uv_error']==patch['movement']==0
            assert patch['removed']==[1332,1345] and patch['added']=={'L':86,'R':86}
            for idx in patch['removed']:
                assert sum(rec['changes']['aft_pockets']['counts'][str(idx)].values())==86
            for k in ('objects','transforms','actions','visibility'):
                assert b[k]==parent[k],k
    if 'TJ • V29 • Dorsal strip' in b['packed']:
        art='TJ • V29 • Dorsal strip'
        alloy='TJ • V29 • Fin insert'
        insert=[k for k in ('Flange','Seat','Shell','Turn')]
        links('V29 • Dorsal strip',[slot('Spine')])
        links('V29 • Fin insert',['M_TJ_V29Insert_V6_Scoop_'+k for k in insert])
        for key,count in ((art,1),(alloy,4)):
            assert b['images'][key][2:]==['Non-Color','STRAIGHT',count]
        if 'spine_finish' in rec['modules']:
            assert rec['modules']==['spine_finish','spine_wedge'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={art,alloy}
            assert b['packed'][art]==sha(W/'art/V29-spine.png')
            assert b['packed'][alloy]==sha(W/'art/V29-grain.png')
            spine='SM_TJ_Spine'
            metal={f'SM_TJ_{k}_{side}'for k in ('AftInset','AftLip','CrownReturn')for side in 'LR'}
            for k in ('geometry','face_slots','topology'):
                assert delta(parent[k],b[k])==[spine],k
            for k in ('uv','materials'):
                assert set(delta(parent[k],b[k]))==metal|{spine},k
            assert set(delta(parent['material_digests'],b['material_digests']))=={
                'M_TJ_Airframe',*['M_TJ_V6_Scoop_'+k for k in insert]}
            for obj in metal:
                assert b['uv'][obj]['layers'][:-1]==parent['uv'][obj]['layers']
                assert b['uv'][obj]['layers'][-1][0]=='UV_V29Insert'
            assert b['uv'][spine]['layers'][-1][0]=='UV_V29Spine'
            assert b['materials'][spine]==[['DATA','M_TJ_V29Spine_Airframe'],['DATA','M_TJ_V6_Scoop_Inside']]
            assert b['topology'][spine]['islands']==1 and not b['topology'][spine]['nonmanifold_edges']
            patch=read(W/f'tests/{name}-spine.json')
            assert patch['checker']==sha(Path(__file__).with_name('spine_check.py'))
            assert patch['source']==b['source'] and patch['parent']==parent['source']
            assert patch['kept']==1196 and patch['removed']==[404,405,406,444,445,446]
            assert patch['normal_error']<.00035 and not patch['uv_error']
            assert patch['delta']==patch['body_overlaps']==0
            assert patch['added']==sum(rec['changes']['spine_wedge']['port'].values())
            for k in ('actions','transforms','visibility'):
                assert b[k]==parent[k],k
        if 'TJ • V34 • Inner finish' in b['packed']:
            outer=b['materials']['H01 • Twenty sheet faces and folded edges'][2][1]
            inside=[q[1]for q in b['materials']['SM_TJ_RimFoldedLining']]
            assert len(inside)==4 and outer=='H01 • Sheet  /  warm alloy'
            links('V34 • Inner finish',inside)
            links('V34 • Sheet edges',[outer])
            for key,path,count in [('Inner finish','inner',4),('Sheet edges','edge',1)]:
                image='TJ • V34 • '+key
                assert b['images'][image]==['FILE',f'//Textures/Exterior/V34-{path}.png','Non-Color','STRAIGHT',count]
            if 'petal_inside' in rec['modules']:
                assert rec['modules']==['petal_inside']
                assert set(b['packed'])-set(parent['packed'])=={
                    'TJ • V34 • Inner finish','TJ • V34 • Sheet edges'}
                for k in ('objects','geometry','topology','materials','face_slots','actions',
                          'transforms','uv','visibility'):
                    assert b[k]==parent[k],k
                assert set(delta(parent['material_digests'],b['material_digests']))=={
                    *inside,outer,'M_TJ_EndShadow'}
                assert set(parent['material_digests'])==set(b['material_digests'])
        if 'TJ • V35 • Primer' in b['packed']:
            labels=[f'SM_TJ_V1_ChuteOpen_{s}' for s in 'LR']
            colour='M_TJ_V35_V1_ChuteLiner'
            links('V35 • Primer',[colour])
            assert b['images']['TJ • V35 • Primer']==[
                'FILE','//Textures/Exterior/V35-primer.png','Non-Color','STRAIGHT',1]
            for ob in labels:
                assert b['materials'][ob][6]==['DATA',colour]
                assert [r[0]for r in b['uv'][ob]['layers']]==['UV_Base','UV_V11End','UV_V35']
            if 'cup_leaves' in rec['modules']:
                assert rec['modules']==['cup_leaves']
                assert set(b['packed'])-set(parent['packed'])=={'TJ • V35 • Primer'}
                assert not delta(parent['material_digests'],b['material_digests'])
                assert b['materials'][labels[0]]==b['materials'][labels[1]]
                assert set(b['material_digests'])-set(parent['material_digests'])=={
                    k for _,k in b['materials'][labels[0]][6:]}
                for k in ('geometry','topology','materials','face_slots','uv'):
                    assert delta(parent[k],b[k])==labels,k
                for k in ('objects','actions','transforms','visibility'):
                    assert b[k]==parent[k],k
                result=read(W/f'tests/{name}-cup.json')
                assert result['source']==b['source']
                assert result['script']==sha(Path(__file__).with_name('cup_check.py'))
                for leaf in labels:
                    topo=b['topology'][leaf]
                    face=result['leaves'][leaf[-1]]
                    assert not topo['nonmanifold_edges'] and topo['signed_volume']>0
                    assert topo['islands']==face['islands'] and face['seat']>0
                    assert not face['self_hits'] and not face['loose']
                    assert face['window']==9 and face['above']==0
    if 'TJ • V38 • Satin' in b['packed']:
        links('V38 • Satin',[slot('V1_CentreSkin')])
        links('V38 • Pressed panels',[b['materials']['SM_TJ_V2_Belly_Rear'][i][1] for i in (0,3,4)])
    if 'TJ • V39 • Wing lip' in b['packed']:
        lip='M_TJ_V8_PaintedReturn'
        links('V39 • Wing lip',[lip])
        for side in 'LR':
            key='SM_TJ_Wing_'+side
            assert any(row[0]=='UV_V7_Registration' for row in b['uv'][key]['layers'])
            assert b['materials'][key][3]==['DATA',lip]
        if 'rim_light' in rec['modules']:
            assert rec['modules']==['rim_light'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={'TJ • V39 • Wing lip'}
            assert b['packed']['TJ • V39 • Wing lip']==sha(W/'art/V39-lip.png')
            assert b['images']['TJ • V39 • Wing lip'][2:]==['Non-Color','STRAIGHT',1]
            assert set(b['material_digests'])==set(parent['material_digests'])
            assert delta(parent['material_digests'],b['material_digests'])==[lip]
            assert rec['changes']['rim_light']['faces']==[[22,22],[22,22]]
            for k in ('geometry','uv','materials','face_slots','objects','transforms',
                      'visibility','topology','actions','owners','emission'):
                assert parent[k]==b[k],k
    if 'TJ • V41 • Shoulder stencil' in b['packed']:
        key='TJ • V41 • Shoulder stencil'
        links('V41 • Shoulder stencil',[slot('Body')])
        assert any(row[0]=='UV_V6_Shoulder' for row in b['uv']['SM_TJ_Body']['layers'])
        if 'shoulder_stencil' in rec['modules']:
            assert rec['modules']==['shoulder_stencil'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={key}
            assert b['packed'][key]==sha(W/'art/V41-shoulder.png')
            assert b['images'][key][2:]==['Non-Color','STRAIGHT',1]
            assert set(b['material_digests'])==set(parent['material_digests'])
            assert delta(parent['material_digests'],b['material_digests'])==[slot('Body')]
            edits=rec['changes']['shoulder_stencil']
            assert edits['image']==key and edits['host']==slot('Body')
            assert edits['layer']=='UV_V6_Shoulder' and edits['faces']==[39,41]
            signs=['SM_TJ_V1_Service_L','SM_TJ_V1_Service_R']
            for sign,count in zip(signs,(1339,1330)):
                t=b['topology'][sign]
                row=edits['sides'][sign[-1]]
                assert row['removed']==count
                assert t['triangles']==row['retained']==parent['topology'][sign]['triangles']-count
                assert t['islands']==23 and t['boundary_edges']<parent['topology'][sign]['boundary_edges']
            for k in ('geometry','uv','topology','face_slots'):
                assert delta(parent[k],b[k])==signs,k
            for k in ('materials','objects','transforms','visibility','actions','owners','emission'):
                assert parent[k]==b[k],k
    if 'TJ • V42 • Port marks' in b['packed']:
        key='TJ • V42 • Port marks'
        links('V42 • Port marks',[slot('Body')])
        if 'port_stamp' in rec['modules']:
            assert rec['modules']==['port_circle','port_stamp']
            assert set(b['packed'])-set(parent['packed'])=={key}
            assert b['packed'][key]==sha(W/'art/V42-stamp.png')
            assert b['images'][key][2:]==['Non-Color','STRAIGHT',1]
            assert rec['changes']['port_stamp']==dict(art=key,layer='UV_V6_Shoulder',
                                                      host=slot('Body'),faces=14)
            edit=rec['changes']['port_circle']
            assert set(b['material_digests'])-set(parent['material_digests'])==set(edit['finishes'])
            assert delta(parent['material_digests'],b['material_digests'])==[slot('Body')]
            for k in ('geometry','uv','topology','face_slots','materials','objects',
                      'transforms','visibility','actions','owners','emission','packed'):
                assert not delta(parent[k],b[k]),k
            log=read(W/f'tests/{name}-circle.json')
            assert log['check']==sha(Path(__file__).with_name('circle_check.py'))
            assert log['source']==b['source']
            assert sorted(log['marks'])==rec['added']==[
                'SM_TJ_V42_Fleck_L','SM_TJ_V42_Fleck_R','SM_TJ_V42_PortCircle']
            for row in [edit['left'],*edit['tips']]:
                part=row['name']
                t=b['topology'][part]
                assert t['triangles']==row['triangles'] and t['islands']==1
                assert t['nonmanifold_edges']==0 and t['signed_volume']>0
                assert b['objects'][part]['parent']==b['objects']['SM_TJ_Body']['parent']
                assert b['uv'][part]['active']=='UV_Base'
                mark=log['marks'][part]
                assert mark['face'][0]>.00007 and mark['hidden'][1]<-.00007
                assert not mark['hits'] and not mark['crossings']
    if 'TJ • V44 • Root marks' in b['packed']:
        key='TJ • V44 • Root marks'
        names=[slot(n+'_L')for n in ('Wing','Cheek','ShoulderRamp')]
        links('V44 • Root marks',names)
        if 'root_patch' in rec['modules']:
            assert rec['modules']==['root_shade','root_patch'] and not rec['added']
            paint=rec['changes']['root_patch']
            assert names==paint['materials'] and paint['map']==key
            assert set(b['packed'])-set(parent['packed'])=={key}
            assert b['packed'][key]==sha(W/'art/V44-root.png')
            assert b['images'][key][2:]==['Non-Color','STRAIGHT',3]
            assert set(b['material_digests'])-set(parent['material_digests'])=={names[-1]}
            assert delta(parent['material_digests'],b['material_digests'])==sorted(
                names[:2]+['M_TJ_V43_ShoulderTip'])
            bands=['SM_TJ_ShoulderRamp_'+s for s in 'LR']
            sheets=['SM_TJ_Cheek_'+s for s in 'LR']+bands
            for k in ('geometry','materials','face_slots'):
                assert delta(parent[k],b[k])==bands
            for k in ('topology','objects','transforms','visibility','actions','owners'):
                assert parent[k]==b[k],k
            assert not delta(parent['emission'],b['emission'])
            assert delta(parent['uv'],b['uv'])==sheets==sorted(paint['layers'])
            for n in sheets:
                a,z=parent['uv'][n],b['uv'][n]
                assert a['active']==z['active'] and a['layers']==z['layers'][:-1]
                assert z['layers'][-1][0]=='UV_V44_Root'
                assert paint['layers'][n]>0
    if 'TJ • V45 • Inboard finish' in b['packed']:
        names=[slot(n)for n in ('Cheek_L','ShoulderRamp_L','Wing_L','Body')]
        links('V45 • Inboard finish',names)
        if 'inboard' in rec['modules']:
            assert rec['modules']==['inboard'] and not rec['added']
            edits=rec['changes']['inboard']
            key='TJ • V45 • Inboard finish'
            assert set(b['packed'])-set(parent['packed'])=={key}
            assert edits['map']==key and b['packed'][key]==sha(W/'art/V45-inboard.png')
            assert b['images'][key][2:]==['Non-Color','CHANNEL_PACKED',4]
            assert sorted(edits['materials'])==sorted(names)
            assert set(b['material_digests'])==set(parent['material_digests'])
            assert delta(parent['material_digests'],b['material_digests'])==sorted(names)
            for k in ('geometry','objects','materials','topology','face_slots','actions',
                      'transforms','owners','emission','visibility'):
                assert b[k]==parent[k],k
            parts=['SM_TJ_Body','SM_TJ_Cheek_L','SM_TJ_ShoulderRamp_L']
            assert delta(parent['uv'],b['uv'])==parts==sorted(edits['charts'])
            for part,chart in zip(parts,['UV_V6_Shoulder','UV_V44_Root','UV_V44_Root']):
                a,c=parent['uv'][part],b['uv'][part]
                assert a['active']==c['active']
                assert [x[:2]for x in a['layers']]==[x[:2]for x in c['layers']]
                assert [p[0]for p,q in zip(a['layers'],c['layers'])if p!=q]==[chart]
            assert len(edits['charts'][parts[0]]['points'])==4
            assert [edits['charts'][n]['added']for n in parts[1:]]==[8,30]
    if 'TJ • V47 • Nose rim' in b['packed']:
        key='TJ • V47 • Nose rim'
        paints=['M_TJ_V47_Shell','M_TJ_V47_Cap']
        links('V47 • Nose rim',paints)
        if 'nose_rim' in rec['modules']:
            assert rec['modules']==['nose_rim'] and not rec['added']
            changes=rec['changes']['nose_rim']
            assert changes['map']==key and changes['materials']==paints
            assert set(b['packed'])-set(parent['packed'])=={key}
            assert b['packed'][key]==sha(W/'art/V47-nose.png')
            assert b['images'][key][2:]==['Non-Color','STRAIGHT',2]
            assert set(b['material_digests'])-set(parent['material_digests'])==set(paints)
            for k in ('actions','objects','visibility','transforms','owners'):
                assert b[k]==parent[k],k
            for k in ('material_digests','emission','trees'):
                assert not delta(parent[k],b[k]),k
            faces=['SM_TJ_V3_NoseLeg_Lip_'+s for s in 'LR']
            curves=['SM_TJ_Front'+part+'_'+s for s in 'LR' for part in ('Boss','Inset')]
            assert delta(parent['geometry'],b['geometry'])==sorted(faces+curves)
            for k in ('materials','face_slots','topology','uv'):
                assert delta(parent[k],b[k])==faces,k
            for obj in faces+curves:
                assert b['objects'][obj]['parent']=='CTRL_TJ_FrontWheel_'+obj[-1]
            for obj in faces:
                t=b['topology'][obj]
                assert not t['nonmanifold_edges'] and t['signed_volume']>0
                assert t['islands']==changes['sides'][obj[-1]]['parts']==10
                assert b['materials'][obj]==[['DATA',v]for v in paints]
                assert b['uv'][obj]['active']==parent['uv'][obj]['active']=='UVMap'
    if 'TJ • V48 • Nose rubber' in b['packed']:
        key='TJ • V48 • Nose rubber'
        paints=['M_TJ_V48_Tyre','M_TJ_V48_ContactBand']
        links('V48 • Nose rubber',paints)
        links('Wheels • LA-5097',['M_TJ_Tyre','M_TJ_V01_MainDisc','M_TJ_WheelFace',paints[0]])
        expected['TJ • Wheels • LA-5097'][-1]=4
        if 'nose_rubber' in rec['modules']:
            assert rec['modules']==['nose_rubber'] and not rec['added']
            changes=rec['changes']['nose_rubber']
            assert changes['map']==key and changes['materials']==paints
            assert set(b['packed'])-set(parent['packed'])=={key}
            assert b['packed'][key]==sha(W/'art/V48-rubber.png')
            assert b['images'][key][2:]==['Non-Color','CHANNEL_PACKED',2]
            assert set(b['material_digests'])-set(parent['material_digests'])==set(paints)
            for k in ('actions','objects','visibility','transforms','owners','geometry','topology','face_slots'):
                assert b[k]==parent[k],k
            for k in ('material_digests','emission','trees'):
                assert not delta(parent[k],b[k]),k
            tyres=['SM_TJ_Front_'+s+'Tyre' for s in 'LR']
            assert changes['parts']==tyres
            for k in ('materials','uv'):
                assert delta(parent[k],b[k])==tyres,k
            for obj in tyres:
                assert b['materials'][obj]==[['DATA',v]for v in paints]
                v=b['uv'][obj]
                assert v['active']==parent['uv'][obj]['active']=='UV_Base'
                assert v['layers'][:-1]==parent['uv'][obj]['layers']
                assert v['layers'][-1][:2]==['UV_V48_Casing',False]
    if 'TJ • V57 • Recess skin' in b['packed']:
        key='TJ • V57 • Recess skin'
        wall='M_TJ_V57_V5_WornSide'
        links('V57 • Recess skin',[wall])
        if 'well_face' in rec['modules']:
            assert rec['modules']==['well_face','bright_arm'] and not rec['added']
            assert set(b['packed'])-set(parent['packed'])=={key}
            assert b['images'][key]==['FILE','//Textures/Exterior/V57-inner.png','Non-Color','STRAIGHT',1]
            assert b['packed'][key]==sha(W/'art/V57-inner.png')
            bars=['M_TJ_V57_WornSleeve','M_TJ_V57_EdgeMetal']
            assert rec['changes']['bright_arm']['finishes']==bars
            assert set(b['material_digests'])-set(parent['material_digests'])=={wall,*bars}
            for k in ('objects','actions','visibility','owners','transforms'):
                assert b[k]==parent[k],k
            for k in ('trees','emission','material_digests','image_materials'):
                assert not delta(parent[k],b[k]),k
            def pair57(stem):
                return ['SM_TJ_'+stem+'_'+sd for sd in 'LR']
            panels=pair57('V1_BrakeSide')
            rods=pair57('AirBrakeDiagonal')
            seats=pair57('V5_BrakeWell')
            lines=pair57('V5_Recess')
            assert delta(parent['geometry'],b['geometry'])==sorted(panels+rods+seats+lines)
            for k in ('materials','face_slots'):
                assert delta(parent[k],b[k])==sorted(panels+rods),k
            assert delta(parent['uv'],b['uv'])==panels
            for n in panels+rods+seats+lines:
                t=b['topology'][n]
                assert t['nonmanifold_edges']==t['inconsistent_winding']==0 and t['signed_volume']>0
                assert t['zero_length_edges']==t['zero_area_faces']==0
                assert t['islands']==parent['topology'][n]['islands']
                if n in panels:
                    assert t['islands']==1 and t['triangles']==1008
                    assert b['materials'][n][2]==['DATA',wall]
                    assert b['uv'][n]['active']=='UV_Base'
                else:
                    assert all(v==parent['topology'][n][c] for c,v in t.items() if c!='signed_volume')
                if n in rods:
                    assert b['materials'][n]==parent['materials'][n]+[['DATA',mat]for mat in bars]
    if 'TJ • V74 • Inboard row' in b['packed']:
        key='TJ • V74 • Inboard row'
        mat='M_TJ_V10Quarter_V6_Airframe'
        links('V74 • Inboard row',[mat])
        if 'shoulder_text' in rec['modules']:
            import numpy as np
            from PIL import Image
            assert rec['modules']==['shoulder_text'] and not rec['added']
            result=rec['changes']['shoulder_text']
            assert result['uv']=='UV_Deck' and result['region_faces']==96
            assert set(delta(parent,b))=={'file','image_materials','images','material_digests',
                                         'packed','source','trees'}
            assert set(b['packed'])-set(parent['packed'])=={key}
            assert b['images'][key]==['FILE','//Textures/Exterior/V74-register.png','Non-Color','CHANNEL_PACKED',1]
            assert b['packed'][key]==result['digest']==sha(W/'art'/'V74-register.png')
            assert b['packed']['TJ • V04 • No-step']==sha(W/'art'/'V74-source.png')
            assert not delta(parent['image_materials'],b['image_materials'])
            assert delta(parent['material_digests'],b['material_digests'])==[mat]
            assert delta(parent['trees'],b['trees'])==['materials/'+mat+'/node_tree']
            a=np.asarray(Image.open(W/'art'/'V74-register.png'))
            assert a.shape==(2048,3072,4)
            y,x=np.where(np.any(a!=[128,128,128,0],axis=-1))
            assert min(x)>325 and max(x)<2782
            assert np.min(abs(y-1023.5))>628 and np.max(abs(y-1023.5))<967
            y,x=np.nonzero(a[:,:,3])
            for side in [True,False]:
                h=y<1024 if side else y>=1024
                for left,right in [(823,1040),(2155,2450)]:
                    q=h&(x>left)&(x<right)
                    assert q.sum()>550
                    assert 136<=np.ptp(x[q])<=167 and 20<=np.ptp(y[q])<48
            assert ((x>823)&(x<1040)|(x>2155)&(x<2450)).all()
    if 'TJ • V73 • Wing points' in b['packed']:
        links('V73 • Wing points',['M_TJ_V1_SkinFastener'])
    if 'TJ • V72 • Plate interior' in b['packed']:
        inner='M_TJ_V72Inside_Study_BrakeInner'
        foot='M_TJ_V72_CoolEnd'
        links('V72 • Plate interior',[inner])
        if 'inside_fold' in rec['modules']:
            assert rec['modules']==['inside_fold'] and not rec['added']
            key='TJ • V72 • Plate interior'
            assert set(b['packed'])-set(parent['packed'])=={key}
            assert b['images'][key]==['FILE','//Textures/Exterior/V72-inside.png','Non-Color','STRAIGHT',1]
            assert b['packed'][key]==sha(W/'art/V72-inside.png')==rec['changes']['inside_fold']['digest']
            assert set(b['material_digests'])-set(parent['material_digests'])=={inner,foot}
            assert set(delta(parent,b))=={'emission','file','geometry','image_materials','images',
                                         'material_digests','materials','packed','source','topology','trees','uv'}
            for k in ('images','packed','image_materials','emission'):
                assert not delta(parent[k],b[k])
            assert delta(parent['material_digests'],b['material_digests'])==['M_TJ_V5_BrakeFold']
            assert delta(parent['trees'],b['trees'])==['materials/M_TJ_V5_BrakeFold/node_tree']
            ribs=['SM_TJ_V5_BrakePlate_'+s for s in 'LR']
            plates=['SM_TJ_AirBrake_'+s for s in 'LR']
            ends=['SM_TJ_AirBrakeReturn_'+s for s in 'LR']
            assert delta(parent['geometry'],b['geometry'])==delta(parent['topology'],b['topology'])==ribs
            assert delta(parent['uv'],b['uv'])==plates
            assert delta(parent['materials'],b['materials'])==sorted(plates+ends)
            for k in ribs:
                t=b['topology'][k]
                assert delta(parent['topology'][k],t)==['signed_volume']
                assert t['signed_volume']>0 and t['islands']==25 and t['triangles']==1084
                assert not (t['zero_area_faces'] or t['inconsistent_winding'] or t['nonmanifold_edges'])
            for k in plates+ends:
                slots=parent['materials'][k][:]
                slots[1 if k in plates else 2]=['DATA',inner if k in plates else foot]
                assert slots==b['materials'][k]
            for k in plates:
                u=b['uv'][k]
                assert u['active']==parent['uv'][k]['active']=='UV_Base'
                assert u['layers'][:-1]==parent['uv'][k]['layers']
                assert u['layers'][-1][:2]==['UV_V72Inside',False]
    assert not delta(expected,b['images']),delta(expected,b['images'])
    for image,row in parent['images'].items():
        check=list(row)
        if image in replacements:check[1]='//Textures/Exterior/'+replacements[image][1]
        if image in bindings:check[-1]=len(bindings[image])
        assert check==b['images'][image],image
    return bindings


def tail_check(name,b,rec):
    if not set(rec['modules']).intersection(('crown_detail','aft_ridge')):return None
    f=read(W/f'tests/{name}-fin.json')
    assert f['sha256']==b['source'] and f['source']==sha(Path(__file__).with_name('fin_test.py'))
    assert f['poses']==385 and f['span']==[349,445,.25] and not f['contacts']
    assert abs(f['apex']-4.666)<1e-6 and f['return_drift']<1e-6
    assert len(f['moving'])==9 and f['checks']==385*9*19
    for side in 'LR':
        key='V11_RudderLip_'+side
        n,p,q=f['strip_vertices']['FinStrip_'+side]
        assert n==26 and .001<p<=q<.00131
        assert f['moving_touch'][key] and key in f['moving']
        for part,fixed in [('FinGlint_'+side,'V11_CrownBack'),('CapStrip_'+side,'Fin'),
                           ('V11_Cheek_'+side,'Fin'),('V11_Cheek_'+side,'CapStrip_'+side),
                           ('V11_CrownFront_'+side,'FinCap'),('V11_CrownPin','V11_CrownBack'),
                           ('V11_CrownBack','Fin'),('FinCap','Fin')]:
            assert f['fixed_touch'][part][fixed]
    for part in rec['added']+['SM_TJ_Fin','SM_TJ_FinCap','SM_TJ_FinInnerEdge']:
        t=b['topology'][part]
        assert not t['nonmanifold_edges'] and t['signed_volume']>0
    return f


def review(name,parent):
    a=audit('v1c');p=audit(parent);b=audit(name)
    rec=read(W/f'models/{name}.json')
    assert p['source']==rec['upstream'] and b['source']==rec['sha256']
    stance=stance_art(name,a,p,b,rec)
    for key in ('timeline','worlds','lights','libraries','lighting','pair_excluded'):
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
            assert delta(p['objects'],b['objects'])==(POST_HOOKS if 'slide' in rec['modules'] else [])
        else:
            assert 'scoops' in rec['modules'] and 'shoulder' in rec['modules']
    slide=stroke52(b)
    if slide:
        assert all(b['objects'][n]['modifiers']==[['Upper seat','HOOK']] for n in POST_HOOKS)
        for n in POST_HOOKS[:2]:
            assert not objects[n]['modifiers']
            objects[n]=dict(objects[n],modifiers=[['Upper seat','HOOK']])
    assert not delta(objects,b['objects']),delta(objects,b['objects'])
    wing=wing_checks(name,a,p,b,rec)
    for key in ('visibility','owners'):
        changes=delta(a[key],b[key])
        assert not changes,(key,changes)
    bindings=check_images(name,a,p,b,rec)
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
    if 'knee' in rec['modules']:
        parts=sorted('SM_TJ_'+n+'_'+sd for sd in 'LR' for n in
            ('V1_Joint','V4_MainTie','V4_MainLine','V4_MainArm','BrightCore','MainLink','MainLinkUpper','Leg','Cuff','MainCuffCatch0','MainCuffCatch1'))
        assert rec['modules']==['knee'] and changed==parts and added==['SM_TJ_V46_Drum_'+sd for sd in 'LR']
        for k in ('objects','transforms','materials','uv','face_slots','visibility'):
            assert (set(b[k])-set(p[k]))==set(added) and not delta(p[k],b[k]),k
        for k in ('actions','material_digests','images','packed','owners'):
            assert p[k]==b[k],k
        for obj in parts+added:
            assert b['objects'][obj]['parent']=='CTRL_TJ_MainSupport_'+obj[-1]
            if obj.startswith(('SM_TJ_BrightCore_','SM_TJ_MainLink_','SM_TJ_MainLinkUpper_')):
                assert b['objects'][obj]['type']=='CURVE'
                continue
            t=b['topology'][obj]
            assert not t['nonmanifold_edges'] and t['signed_volume']>0
            if obj in parts:
                for k in ('triangles','vertices','edges','islands'):
                    assert p['topology'][obj][k]==t[k]
            else:
                assert t['islands']==2 and t['triangles']==1220
                assert b['materials'][obj]==p['materials']['SM_TJ_V4_MainTie_'+obj[-1]]
    ledge=None
    if 'shoulder_ledge' in rec['modules']:
        parts=['SM_TJ_ShoulderRamp_'+x for x in 'LR']
        assert rec['modules']==['shoulder_ledge'] and changed==parts and not added
        for key in ('objects','actions','transforms','owners','packed','images','visibility'):
            assert p[key]==b[key],key
        for key in ('topology','materials','uv','face_slots'):
            assert delta(p[key],b[key])==parts,key
        old='M_TJ_HalfShade'
        assert [n for n,entries in p['materials'].items()if ['DATA',old]in entries]==parts
        assert delta(p['material_digests'],b['material_digests'])==[old]
        assert old not in b['material_digests']
        assert set(b['material_digests'])-set(p['material_digests'])=={
            'M_TJ_V43_ShoulderSide','M_TJ_V43_ShoulderTip'}
        ledge=read(W/f'tests/{name}-ledge.json')
        assert ledge['source']==b['source'] and ledge['check']==sha(Path(__file__).with_name('ledge_check.py'))
        for n in parts:
            side=n[-1]
            layer=rec['changes']['shoulder_ledge'][side]
            q=ledge['sides'][side]
            assert layer['name']==n and layer['shaded']==420
            rows,cols=layer['rows'],layer['columns']
            t=b['topology'][n]
            assert t['islands']==1 and t['vertices']==rows*cols
            assert t['triangles']==layer['triangles']==2*(rows-1)*(cols-1)
            assert t['boundary_edges']==t['nonmanifold_edges']==2*(rows+cols-2)
            assert b['objects'][n]['modifiers']==[['Thin return','SOLIDIFY']]
            assert b['uv'][n]['active']=='UV_Base'
            assert set(q['overlaps'])=={'SM_TJ_Body','SM_TJ_Wing_'+side,'SM_TJ_Cheek_'+side}
            assert all(q['overlaps'].values()) and not q['other'] and not q['crossings']
            assert min(q['crown'])>.0001 and min(q['uv'])>0
            assert len(q['edge'])==4 and all(v['heights'][1]<-.00001 for v in q['edge'].values())
            assert sum(v['samples'] for v in q['edge'].values())==20*(rows+cols-2)
    reg=None
    if 'root_patch' in rec['modules']:
        reg=read(W/f'tests/{name}-root.json')
        assert reg['source']==b['source'] and reg['check']==sha(Path(__file__).with_name('root_check.py'))
        ledge=read(W/f'tests/{name}-ledge.json')
        assert ledge['source']==b['source'] and ledge['check']==sha(Path(__file__).with_name('ledge_check.py'))
        for side in 'LR':
            assert rec['changes']['root_shade'][side]['vertices']==84
            field=reg['sides'][side]
            assert field['worst']<.0001 and not field['missing']
            assert field['counts']=={'Wing':259,'ShoulderRamp':16}
            q=ledge['sides'][side]
            assert all(q['overlaps'].values()) and not q['other'] and not q['crossings']
            assert min(q['crown'])>.0001 and min(q['uv'])>0
            assert len(q['edge'])==4 and all(v['heights'][1]<-.00001 for v in q['edge'].values())
    if 'inboard' in rec['modules']:
        reg=read(W/f'tests/{name}-inboard.json')
        assert reg['source']==b['source'] and reg['check']==sha(Path(__file__).with_name('inboard_check.py'))
        areas=reg['areas']
        assert areas['pale']['owners']=={'Cheek_L':256} and areas['red']['owners']=={'Body':256}
        assert areas['step']['owners']=={'Cheek_L':33,'Wing_L':103,'ShoulderRamp_L':11}
        assert max(r['worst']for r in areas.values())<.0001
        prior=read(W/f'tests/{name}-root.json')
        assert prior['source']==b['source'] and prior['check']==sha(Path(__file__).with_name('root_check.py'))
        assert all(q['worst']<.0001 and not q['missing']for q in prior['sides'].values())
    grille=None
    if 'shoulder_grille' in rec['modules']:
        assert rec['modules']==['shoulder_grille'] and not added
        stems=['Oval','OvalRim',*('OvalBar'+str(j) for j in range(-2,3))]
        body='SM_TJ_Body'
        meshes=[body,'SM_TJ_Oval_L','SM_TJ_Oval_R']
        assert changed==sorted([body]+['SM_TJ_'+k+'_'+s for s in 'LR'for k in stems])
        for k in ('topology','face_slots','uv'):
            assert delta(p[k],b[k])==meshes
        assert delta(p['materials'],b['materials'])==changed
        for k in ('images','packed','objects','actions','owners','visibility','transforms'):
            assert p[k]==b[k],k
        assert not delta(p['material_digests'],b['material_digests'])
        assert set(b['material_digests'])-set(p['material_digests'])=={
            'M_TJ_V40_'+k for k in ('Rim','Side','Shade','Bar')}
        assert b['topology'][body]['boundary_edges']==p['topology'][body]['boundary_edges']==126
        assert [q[0]for q in p['uv'][body]['layers']]==[q[0]for q in b['uv'][body]['layers']]
        grille=read(W/f'tests/{name}-grille.json')
        assert grille['source']==b['source']
        assert grille['script']==sha(Path(__file__).with_name('grille_check.py'))
        patch=grille['body']
        assert patch['removed']==[696,697,708,709,736,737,748,749]
        assert patch['parent']==p['source'] and patch['retained']==2042 and patch['added']==1152
        assert patch['moved']==[737,749] and patch['uv_error']==0 and patch['layers']==7
        assert patch['normal_error']<.00053
        for key in meshes[1:]:
            side=grille['sides'][key[-1]]
            topo=b['topology'][key]
            assert topo['islands']==5 and topo['signed_volume']>0 and not topo['nonmanifold_edges']
            assert side['seats']==list(range(5)) and not side['review']
            assert side['parts']['count']==side['parts']['attached']
            assert [r['vanes']for r in side['caps']]==[[j] for j in range(5)]
            assert all(len(r['seats'])==2 and min(r['seats'])>.0001 for r in side['caps'])
            assert not any(side['clearances'].values()) and not any(side['self'].values())
            assert side['smallest_blade_uv']>.0001
            assert len(side['samples'])==18 and all(
                r['correct_side'] and not r['others'] for r in side['samples'])
    if 'ventral_panels' in rec['modules']:
        label='SM_TJ_V2_Belly_Rear'
        assert rec['modules']==['ventral_panels','ventral_finish'] and not added and changed==[label]
        for k in ('topology','uv','materials','face_slots'):
            assert delta(p[k],b[k])==changed,k
        for k in ('actions','objects','visibility','transforms'):
            assert p[k]==b[k],k
        assert set(b['packed'])-set(p['packed'])=={'TJ • V38 • Satin','TJ • V38 • Pressed panels'}
        for key,file in [('Satin','satin'),('Pressed panels','panels')]:
            image='TJ • V38 • '+key
            assert b['packed'][image]==sha(W/f'art/V38-{file}.png')
            assert b['images'][image][2:4]==['Non-Color','STRAIGHT']
        retired={'M_TJ_V2_Belly_'+k for k in ('Skin','Slate','Return')}
        previous=p['material_digests']
        actual=b['material_digests']
        assert set(previous)-set(actual)==retired
        assert set(actual)-set(previous)=={'M_TJ_V38_'+k[5:]for k in retired}
        assert set(delta(previous,actual))==retired|{'M_TJ_V12Web_DoorPaint'}
        assert b['materials'][label]==[[bind,'M_TJ_V38_'+k[5:] if k in retired else k]
                                      for bind,k in p['materials'][label]]
        topo=b['topology'][label]
        assert topo['islands']==11 and topo['signed_volume']>0 and not topo['nonmanifold_edges']
        assert not topo['inconsistent_winding'] and not topo['zero_area_faces']
        assert topo['triangles']==rec['changes']['ventral_panels']['triangles']
        assert [q[0]for q in b['uv'][label]['layers']]==['UV_Base']
        sheet=read(W/f'tests/{name}-ventral.json')
        assert sheet['source']==b['source'] and sheet['script']==sha(Path(__file__).with_name('ventral_check.py'))
        assert sheet['details']['attached']==sheet['details']['count']==11
        assert not sheet['review'] and not any(sheet['separate'].values()) and not sheet['self_hits']
        assert len(sheet['outer'])==4 and all(q['lo']>.0001 and not q['below'] for q in sheet['outer'])
    if 'cup_mark' in rec['modules']:
        label='SM_TJ_V1_ChuteClosed_R'
        assert rec['modules']==['cup_mark'] and not added and changed==[label]
        for k in ('topology','uv','materials','face_slots'):
            assert delta(p[k],b[k])==changed,k
        for k in ('images','packed','actions','objects','visibility','transforms'):
            assert p[k]==b[k],k
        assert not delta(p['material_digests'],b['material_digests'])
        assert set(b['material_digests'])-set(p['material_digests'])=={'M_TJ_V37_Recess'}
        assert b['materials'][label]==p['materials'][label]+[
            ['DATA','M_TJ_V37_Recess'],['DATA','M_TJ_V1_ChuteEdge']]
        topo=b['topology'][label]
        assert topo['islands']==1 and topo['signed_volume']>0 and not topo['nonmanifold_edges']
        assert topo['triangles']==p['topology'][label]['triangles']+72
        assert [q[0]for q in b['uv'][label]['layers']]==['UV_Base','UV_V11End']
        sill=read(W/f'tests/{name}-sill.json')
        assert sill['source']==b['source'] and sill['script']==sha(Path(__file__).with_name('sill_check.py'))
        assert not sill['review'] and not any(sill['separate'].values()) and label in sill['separate']
    if 'cup_centre' in rec['modules']:
        assert rec['modules']==['cup_centre']
        main='SM_TJ_FinBase'
        detail='SM_TJ_V36_LowerFrame'
        assert changed==[main] and added==[detail]
        for k in ('face_slots','topology'):
            assert delta(p[k],b[k])==changed,k
        for k in ('objects','uv','materials','visibility','transforms'):
            assert not delta(p[k],b[k]),k
        for k in ('material_digests','actions','images','packed'):
            assert p[k]==b[k],k
        assert b['topology'][detail]['triangles']==rec['changes']['cup_centre']['relief']
        assert all(b['topology'][main][k]==val for k,val in p['topology'][main].items() if k!='signed_volume')
        for item in (main,detail):
            topo=b['topology'][item]
            assert topo['signed_volume']>0 and not topo['nonmanifold_edges']
            assert not topo['inconsistent_winding'] and not topo['zero_area_faces']
        sill=read(W/f'tests/{name}-sill.json')
        caps=read(W/f'tests/{name}-cup.json')
        for data,file in ((sill,'sill_check.py'),(caps,'cup_check.py')):
            assert data['source']==b['source'] and data['script']==sha(Path(__file__).with_name(file))
        assert not sill['review'] and not any(sill['self_hits'].values())
        assert sill['details']['attached']==sill['details']['count']==b['topology'][detail]['islands']==31
        assert len(sill['separate'])==6 and not any(sill['separate'].values())
        assert set(caps['leaves'])==set('LR')
        for door in caps['leaves'].values():
            assert not door['self_hits'] and not door['loose'] and door['seat']>0
            assert door['window']==9 and door['above']==0
    if 'petals' in rec['modules']:
        sheet='H01 • Twenty sheet faces and folded edges'
        rim='SM_TJ_Rim'
        assert rec['modules']==['petals'] and not added
        rebuilt=[sheet,'SM_TJ_RimEdgeReturns','SM_TJ_RimFoldedLining']
        curves=[f'SM_TJ_RearDivision_{i:02}'for i in range(0,40,2)]
        assert changed==sorted([rim,*rebuilt,*curves])
        assert rec['changes']['petals']['divisions']==len(curves)
        assert delta(p['materials'],b['materials'])==[rim]
        assert b['materials'][rim]==p['materials'][rim]+[['DATA','H01 • Underlap']]
        assert delta(p['face_slots'],b['face_slots'])==sorted([rim,*rebuilt])
        for k in ('uv','topology'):
            assert delta(p[k],b[k])==rebuilt,k
        assert delta(p['material_digests'],b['material_digests'])==rec['changes']['petals']['tones']==[
            'H01 • Returns  /  heat shadow','H01 • Underlap']
        for k in ('objects','images','packed','actions','transforms','visibility'):
            assert p[k]==b[k],k
        assert [q[0]for q in b['uv'][sheet]['layers']]==['UV_H01','UV_Metal']
        assert rec['changes']['petals']['recessed']==80
        assert not b['topology'][sheet]['nonmanifold_edges']
        assert b['topology'][sheet]['signed_volume']>0
        for item,part in zip(rebuilt,('sheet','returns','lining'),strict=True):
            assert b['topology'][item]['islands']==rec['changes']['petals'][part]['sectors']==12
        inspected=read(W/f'tests/{name}-metal.json')
        previous=read(W/f'tests/{parent}-metal.json')
        for record,digest in ((inspected,b['source']),(previous,p['source'])):
            assert record['test']==sha(Path(__file__).with_name('metal_check.py'))
            assert record['source']==digest
        assert inspected['islands']==dict(Sheet=12,RimEdgeReturns=12,RimFoldedLining=12)
        for field in ('boundary_or_winding','self_hits'):
            assert not any(inspected[field].values())
        assert set(inspected['hits'])<={'Sheet/FinBase','RimEdgeReturns/Rim'}<=set(previous['hits'])
    if 'aft_grilles' in rec['modules']:
        assert rec['modules']==['aft_grilles'] and not added
        assert changed==['SM_TJ_V1_FloorGrille_L','SM_TJ_V1_FloorGrille_R']
        for k in ('materials','uv','face_slots','topology'):
            assert delta(p[k],b[k])==changed,k
        for k in ('objects','material_digests','images','packed','actions','transforms'):
            assert p[k]==b[k],k
        for grille,cols in zip(changed,(5,10),strict=True):
            after=b['topology'][grille]
            surface=rec['changes']['aft_grilles'][grille[-1]]
            assert surface['columns']==cols and surface['rows']==3
            assert surface['face_clearance']>.013 and after['triangles']==surface['triangles']
            assert after['islands']==1 and after['signed_volume']>0
            assert not after['nonmanifold_edges'] and not after['inconsistent_winding']
            assert b['materials'][grille]==p['materials'][grille]+[['DATA','M_TJ_V27_Nickel']]
    if 'shelf' in rec['modules']:
        assert rec['modules']==['shelf'] and not added
        assert changed==['SM_TJ_Wing_L','SM_TJ_Wing_R']
        for k in ('objects','materials','uv','face_slots','material_digests',
                  'transforms','actions','images','packed'):
            assert p[k]==b[k],k
        # Taking thickness out of the rim can offset added plan area.
        # The two wings differ upstream, so compare the signed changes.
        volumes=[]
        for wing_name in changed:
            old,now=(v['topology'][wing_name] for v in (p,b))
            assert {k:val for k,val in old.items() if k!='signed_volume'}=={
                k:val for k,val in now.items() if k!='signed_volume'}
            assert min(old['signed_volume'],now['signed_volume'])>0
            volumes.append(now['signed_volume']-old['signed_volume'])
            tested=rec['changes']['shelf'][wing_name[-1]]
            assert tested['vertices']==8 and tested['triangle_alignment']>.95
        assert abs(volumes[0]-volumes[1])<1.e-7 and 0<abs(volumes[0])<.001
    if 'spine_row' in rec['modules']:
        assert rec['modules']==['spine_row']
        labels=lambda seq:sorted('SM_TJ_'+k for k in seq.split())
        assert added==labels('V28_Dome V28_Pads V28_Pale')
        assert sorted(changed)==labels('Body Spine FinBase V6_Scoop_Brow Blade BladeFoot '
                    'WhiteBreak AmberBreak AftJoin AftGlint_L AftGlint_R AftGlintLens_L '
                    'AftGlintLens_R BackInlet_L BackInlet_R')
        assert delta(p['materials'],b['materials'])==labels('Blade WhiteBreak')
        for key in ('uv','face_slots','material_digests','transforms','actions'):
            assert not delta(p[key],b[key]),key
        assert b['packed']==p['packed']
    inlet=None
    if 'insert_metal' in rec['modules']:
        assert rec['modules']==['insert_metal'] and not added
        result=rec['changes']['insert_metal']
        plate=['SM_TJ_AftInset_'+sd for sd in 'LR']
        points=['SM_TJ_AftLip_'+sd for sd in 'LR']
        assert set(delta(p,b))=={'file','source','topology','material_digests',
                               'geometry','trees','face_slots'}
        assert changed==delta(p['topology'],b['topology'])==plate+points
        assert delta(p['face_slots'],b['face_slots'])==points
        mats=['M_TJ_V29Insert_V6_Scoop_'+k for k in ('Flange','Seat','Shell')]
        assert delta(p['material_digests'],b['material_digests'])==result['metals']==mats
        assert delta(p['trees'],b['trees'])==['materials/'+k+'/node_tree' for k in mats]
        for k in plate+points:
            t=b['topology'][k]
            assert delta(p['topology'][k],t)==['signed_volume']
            assert t['signed_volume']>0 and not t['nonmanifold_edges']
            assert (t['vertices'],t['triangles'],t['islands'])==(
                (167,330,1) if k in plate else (416,768,16))
        for sd in 'LR':
            fit=result['fit'][sd]
            assert fit['plate']==167 and fit['points']==416 and 0.<fit['peak']<.01
            assert result['centres'][sd]==128
    if 'inner_rim' in rec['modules']:
        assert rec['modules']==['inner_rim'] and not (changed or added)
        assert {k for k in b if b[k]!=p[k]}=={'file','source','trees','material_digests','uv'}
        material='M_TJ_Opening'
        mouths=['SM_TJ_Mouth_'+sd for sd in 'LR']
        assert delta(p['material_digests'],b['material_digests'])==[material]
        assert set(b['material_digests'])==set(p['material_digests'])
        assert delta(p['uv'],b['uv'])==mouths
        report=rec['changes']['inner_rim']
        assert report['material']==material and set(report['sides'])==set(mouths)
        for key in mouths:
            old,now=p['uv'][key],b['uv'][key]
            assert old['active']==now['active']=='UV_Base'
            assert now['layers'][:-1]==old['layers']
            assert now['layers'][-1][:2]==['UV_V75_Return',False]
            assert report['sides'][key]['rim']==40
    if 'inlet_shape' in rec['modules']:
        assert rec['modules']==['inlet_shape'] and not added
        assert set(changed)=={'SM_TJ_'+k for k in rec['changes']['inlet_shape']['vertices']}
        heels={'SM_TJ_DividerHeel_'+s for s in 'LR'}
        for key in ('uv','face_slots','materials'):
            assert set(delta(p[key],b[key]))==heels,key
        assert delta(p['material_digests'],b['material_digests'])==['M_TJ_Opening']
        for key in ('packed','images','transforms','actions'):
            assert p[key]==b[key],key
    step=None
    if 'warning_step' in rec['modules']:
        assert rec['modules']==['warning_step'] and not added
        cheeks=['SM_TJ_Cheek_L','SM_TJ_Cheek_R']
        for k in ('geometry','uv','materials','face_slots','topology'):
            assert delta(p[k],b[k])==cheeks,k
        for k in ('actions','transforms','images','packed','material_digests'):
            assert p[k]==b[k],k
        step=read(W/f'tests/{name}-step.json')
        assert step['source']==b['source'] and step['parent']==p['source']
        assert step['code']==sha(Path(__file__).with_name('step_check.py'))
        assert set(step['sides'])=={'L','R'}
        for obj in cheeks:
            side=step['sides'][obj[-1]]
            assert b['materials'][obj]==p['materials'][obj]+[['DATA','M_TJ_Break']]
            assert side['same_open_edges']==b['topology'][obj]['boundary_edges']
            assert side['replaced_faces']==44 and side['parent_kept_faces']==681
            assert side['maximum_normal_difference_on_retained_faces']<.00035
            assert side['maximum_displacement_on_retained_faces']<.000003
            assert side['max_base_or_warning_uv_error']<.00001
            assert side['overlap_old_new'][1]['affected']==0
            assert p['uv'][obj]['active']==b['uv'][obj]['active']
            assert [q[:2] for q in p['uv'][obj]['layers']]==[q[:2] for q in b['uv'][obj]['layers']]
    if 'inlet_shape' in rec['modules'] or 'inner_rim' in rec['modules'] or step:
        inlet=read(W/f'tests/{name}-joins.json')
        assert inlet['source']==b['source'] and inlet['parent']==p['source']
        assert inlet['script']==sha(Path(__file__).with_name('intake_check.py'))
        assert set(inlet['attachments'])=={'L','R'}
        for side,side_data in inlet['attachments'].items():
            assert max(side_data['ring_mismatch'].values())<1.e-5
            assert not any(side_data['mouth_intersections'].values())
            assert len(side_data['spans'])==4 and min(side_data['joins'].values())>0
        assert max(v['max_nearest_delta']for v in inlet['mirror'].values())<.00008
    keys=('zero_area_faces','zero_length_edges','inconsistent_winding','isolated_vertices','wire_edges','multi_face_edges')
    for n in changed+added:
        if n not in b['topology']:continue
        issues=[k for k in keys if b['topology'][n][k]>p['topology'].get(n,{}).get(k,0)]
        assert not issues,(n,issues)
        if n in added:
            assert b['objects'][n]['parent'] and b['uv'][n]['active'],n
    # Include the H01 exterior metal where V33 changes the historical sheet ID.
    count=lambda a:sum(q['triangles'] for q in a['topology'].values())
    joints=read(W/f'tests/{name}-interfaces.json')
    assert joints['sha256']==b['source']
    assert not joints['review'],joints['review'][:2]
    if 'TJ • V47 • Nose rim' in b['packed']:
        for sd in 'LR':
            rows=[row for sample in joints['samples'] for row in sample['pairs']
                  if 'SM_TJ_V3_NoseLeg_Lip_'+sd in row.get('objects',[])]
            assert len(rows)==1 and rows[0]['attached']==rows[0]['count']==12
    if 'SM_TJ_V46_Drum_R' in b['objects']:
        for sd in 'LR':
            rows=[row for sample in joints['samples'] for row in sample['pairs']
                  if 'SM_TJ_V46_Drum_'+sd in row.get('objects',[])]
            assert len(rows)==1 and rows[0]['attached']==rows[0]['count']
    refit='TJ • V14 • Nose lining' in b['packed']
    if refit:
        arm=['SM_TJ_FrontBrace']
        seats=[q for s in joints['samples'] for q in s['pairs'] if q.get('objects')==arm]
        arm_count=b['topology'][arm[0]]['islands']
        assert len(seats)==len(joints['frames']['gear']) and all(q['attached']==q['count']==arm_count for q in seats)
    if 'TJ • V15 • Wing wash' in b['packed']:
        for side in 'LR':
            marks=[q for s in joints['samples'] for q in s['pairs']
                   if q.get('kind')=='upper marks' and q.get('b')=='SM_TJ_Wing_'+side]
            assert len(marks)==len(joints['frames']['rear'])>0
            assert all(q['count']==478 and .00002<q['low']<=q['high']<.00088 for q in marks)
    if 'TJ • V16 • Swept edge' in b['packed']:
        for side in 'LR':
            host='SM_TJ_Wing_'+side
            edges=[r for t in joints['samples'] for r in t['pairs']
                   if r.get('kind')=='edge ink' and r.get('b')==host]
            faces=[r for t in joints['samples'] for r in t['pairs']
                   if r.get('kind')=='edge faces' and r.get('a')==host]
            assert len(edges)==4*len(faces)==4*len(joints['frames']['rear'])
            assert all(r['count']==2184 and not r['flagged'] for r in faces)
            assert sorted(r['count'] for r in edges)==sorted([41,41,73,73]*len(faces))
            assert all(r['hits'] and r['high']<.00002 for r in edges)
    if 'SM_TJ_V28_Dome' in b['objects']:
        pads=[r for sample in joints['samples'] for r in sample['pairs']
              if 'SM_TJ_V28_Pads' in r.get('objects',[])]
        assert len(pads)==len(joints['frames']['rear']) and all(
              r['count']==r['attached']==29 for r in pads)
    # Only the reprofiled tread meshes can use the V49 motion baseline.
    # Earlier versions retain exact V1c wheel comparisons.
    tyres=['SM_TJ_Front_'+sd+'Tyre' for sd in 'LR']
    caps=[b['geometry'][k] for k in tyres]
    new_tread=caps==[
        'f4ee21a95830e07abd6135af1fbca9b6c5982fa79e31279e86fe58ad63da07e5',
        '4ab675a4707276011f00e3a7ee9468cb1cec5f0c9936c2e8027a53801310abe2']
    if 'nose_tread' in rec['modules']:
        assert new_tread and rec['modules']==['nose_tread'] and not rec['added']
        for k in ('actions','objects','visibility','transforms','owners','materials','material_digests',
                  'packed','images','emission','trees'):
            assert b[k]==p[k],k
        for k in ('geometry','topology','uv','face_slots'):
            assert delta(p[k],b[k])==tyres,k
        for sd,k in zip('LR',tyres):
            info=rec['changes']['nose_tread'][sd]
            t=b['topology'][k]
            assert t['islands']==1 and t['signed_volume']>0 and not t['nonmanifold_edges']
            assert t['vertices']==info['count']==64*43 and t['triangles']==5504
            assert info['grooves']==5
            assert b['uv'][k]['active']==p['uv'][k]['active']=='UV_Base'
            assert [v[:2] for v in b['uv'][k]['layers']]==[v[:2] for v in p['uv'][k]['layers']]
    else:
        assert caps==[p['geometry'][k] for k in tyres]
    if 'wheel_seat' in rec['modules']:
        assert rec['modules']==['wheel_seat'] and not rec['added']
        info=rec['changes']['wheel_seat']
        axle=info['axle']
        assert axle=='SM_TJ_FrontAxle'
        assert b['objects'][axle]['parent']=='CTRL_TJ_FrontCarrier'
        t=b['topology'][axle]
        assert t['islands']==2 and t['signed_volume']>0 and not t['nonmanifold_edges']
        assert b['materials'][axle]==[['DATA','M_TJ_V3_NoseLeg_'+q] for q in ('YokeCast','YokeGroove')]
        discs=[]
        lips=[]
        all_parts=[axle]
        for side in 'LR':
            moved=info['moved'][side]
            hubs=['SM_TJ_Front_'+side+k for k in ('Hub','Centre')]
            discs.extend(hubs)
            lips.append('SM_TJ_V3_NoseLeg_Lip_'+side)
            curves=['SM_TJ_Front'+q+'_'+side for q in ('Rim','Boss','Inset')]
            insets=[f'SM_TJ_HubInset1_{i}_{side}' for i in range(8)]
            assert moved==hubs+[lips[-1]]+curves+insets
            assert all(b['objects'][n]['parent']=='CTRL_TJ_FrontWheel_'+side for n in moved)
            assert all(b['materials'][n]==p['materials'][n]+[['DATA','M_TJ_V3_NoseLeg_OilEdge']]
                       for n in hubs)
            all_parts.extend(moved)
        for k in ('actions','objects','visibility','transforms','owners','packed','images',
                  'material_digests','emission','trees'):
            assert p[k]==b[k],k
        assert delta(p['geometry'],b['geometry'])==sorted(all_parts)
        assert delta(p['uv'],b['uv'])==sorted([axle]+lips)
        assert delta(p['topology'],b['topology'])==sorted([axle]+lips+discs)
        for k in ('materials','face_slots'):
            assert delta(p[k],b[k])==sorted([axle]+discs),k
        for n in discs+lips:
            assert p['topology'][n]['islands']==b['topology'][n]['islands']
            assert p['topology'][n]['vertices']==b['topology'][n]['vertices']
            assert b['topology'][n]['signed_volume']>0
        assert len([1 for sample in joints['samples'] for r in sample['pairs']
                    if r.get('a') in lips and r.get('b') in tyres and
                    not r['triangle_pairs'] and min(r['a_to_b'],r['b_to_a'])>.0005])==62
    if 'reflector' in rec['modules']:
        assert rec['modules']==['reflector'] and not rec['added']
        assert changed==['SM_TJ_LightGlass_L','SM_TJ_LightGlass_R']
        for k in ('uv','topology','materials','face_slots'):
            assert delta(p[k],b[k])==changed,k
        assert delta(p['material_digests'],b['material_digests'])==['M_TJ_Lens']
        assert delta(p['trees'],b['trees'])==['materials/M_TJ_Lens/node_tree']
        for k in ('actions','objects','visibility','transforms','owners','packed','images','emission'):
            assert p[k]==b[k],k
        for n in changed:
            sd=n[-1]
            model=rec['changes']['reflector'][sd]
            assert model['name']==n
            t=b['topology'][n]
            assert t['triangles']==model['triangles'] and t['vertices']==model['vertices']
            assert t['islands']==1 and t['signed_volume']>0 and not t['nonmanifold_edges']
            assert not t['inconsistent_winding'] and not t['zero_area_faces']
            assert b['objects'][n]['parent']=='CTRL_TJ_Light_'+sd
            assert b['materials'][n]==p['materials'][n]+[['DATA','M_TJ_V3_NoseLeg_YokeCast']]
            assert b['uv'][n]['active']=='UV_Base'
            gear=[x for x in joints['samples'] if x['frame'] in joints['frames']['gear']]
            assert [x['frame'] for x in gear]==joints['frames']['gear'] and len(gear)==31
            for sample in gear:
                def lamp_pair(item):
                    return next(row for row in sample['pairs'] if {row.get('a'),row.get('b')}=={n,'SM_TJ_'+item+'_'+sd})
                seat=lamp_pair('LightFace')
                assert len(seat['island_gaps'])==1 and seat['island_gaps'][0]<.0001
                assert not seat['behind_0015']
                cover=lamp_pair('V1_LampCover')
                assert not cover['triangle_pairs'] and min(cover['a_to_b'],cover['b_to_a'])>.0005
    check52=None
    if 'slide' in rec['modules']:
        assert rec['modules']==['slide'] and slide and not stroke52(p) and not added
        assert changed==['SM_TJ_NoseBand4']
        for k in ('visibility','owners','topology','uv','face_slots','materials','material_digests',
                  'transforms','images','packed','trees','emission'):
            assert p[k]==b[k],k
        for n in POST_HOOKS:
            assert not p['objects'][n]['modifiers']
            assert b['objects'][n]==dict(p['objects'][n],modifiers=[['Upper seat','HOOK']])
        check52=read(W/f'tests/{name}-slide.json')
        assert check52['sha256']==b['source'] and check52['script']==sha(Path(__file__).with_name('slide_check.py'))
        assert check52['base']==[p['actions'][k]['digest'] for k in POST_ACTIONS]
        assert check52['samples']==451 and not check52['loose']
        assert check52['carrier_drift']<.000005 and check52['shaft_error']<.000002
        assert abs(check52['max_extension']-.155094)<.000002
        for view in ('clean','pair'):
            before=read(W/f'tests/{parent}-{view}-full.json')
            after=read(W/f'tests/{name}-{view}-full.json')
            assert before['sha256']==p['source'] and before['frames']==after['frames']
            for l,r in zip(before['samples'],after['samples'],strict=True):
                for sd in 'LR':
                    left,right=[row['wheels']['Front_'+sd+'Tyre'] for row in (l,r)]
                    assert abs(left['floor']-right['floor'])<1e-6
                    assert max(abs(u-v) for x,y in zip(left['bounds'],right['bounds'])
                               for u,v in zip(x,y))<1e-6
    if 'brace_clip' in rec['modules']:
        n='SM_TJ_FrontBrace'
        assert changed==[n] and rec['modules']==['brace_clip'] and not added
        for k in ('face_slots','topology','uv'):
            assert delta(p[k],b[k])==changed,k
        for k in ('actions','materials','material_digests','transforms','objects','images','visibility',
                  'owners','trees','packed','emission'):
            assert b[k]==p[k],k
        tab=rec['changes']['brace_clip']
        assert tab['unchanged_points']==1000 and tab['strip']==[1000,1096]
        assert p['topology'][n]['islands']==12
        t=b['topology'][n]
        assert t['vertices']==tab['vertices']==1640 and t['triangles']==tab['triangles']
        assert t['signed_volume']>0 and t['islands']==14 and t['nonmanifold_edges']==0
        assert t['inconsistent_winding']==t['zero_area_faces']==0
        assert b['uv'][n]['active']=='UV_Base'
    if 'long_bay' in rec['modules']:
        assert rec['modules']==['long_bay'] and not added and narrow_bay(b)
        shell='SM_TJ_Body'
        cover=['SM_TJ_FrontLeaf_'+side for side in 'LR']
        edited=[n for n in LEAF_POSE if n.startswith('SM_TJ_')]
        well=['SM_TJ_FrontWell'+suffix for suffix in ('','Back','Border','Lip')]
        assert changed==sorted([shell,*edited,*well])
        assert delta(p['topology'],b['topology'])==sorted([shell,*[n for n in edited if 'Edge' not in n]])
        assert delta(p['face_slots'],b['face_slots'])==[shell]
        assert delta(p['uv'],b['uv'])==[shell,*cover]
        assert delta(p['material_digests'],b['material_digests'])==['M_TJ_V1_ChinPale']
        assert delta(p['trees'],b['trees'])==['materials/M_TJ_V1_ChinPale/node_tree']
        for k in ('actions','materials','objects','images','visibility','owners','packed','emission'):
            assert p[k]==b[k],k
        for k in ('vertices','polygons','triangles','boundary_edges','nonmanifold_edges'):
            expected={'vertices':16,'polygons':14,'triangles':36,'boundary_edges':-4,'nonmanifold_edges':-4}
            assert b['topology'][shell][k]==p['topology'][shell][k]+expected[k]
        for key in (shell,*edited,*well):
            if key in b['topology']:
                t=b['topology'][key]
                assert not any(t[k] for k in ('zero_area_faces','zero_length_edges',
                                              'inconsistent_winding','multi_face_edges','isolated_vertices'))
        assert len(b['uv'][shell]['layers'])==7 and b['topology'][shell]['islands']==1
        assert b['topology'][shell]['boundary_edges']==122
    if 'aft_ridge' in rec['modules']:
        foot='SM_TJ_FinBase'
        ink=['SM_TJ_V1_HousingInk_'+sd for sd in 'LR']
        assert changed==[foot,*ink] and not added
        for k in ('face_slots','materials','uv'):
            assert delta(p[k],b[k])==ink,k
        for k in ('objects','actions','visibility','owners','transforms','image_materials'):
            assert b[k]==p[k],k
        for k in ('trees','emission','material_digests'):
            assert not delta(p[k],b[k]),k
        assert set(b['material_digests'])-set(p['material_digests'])=={'M_TJ_V55_GreyHead','M_TJ_V55_Ring'}
        edits=rec['changes']['aft_ridge']
        bounds=edits['crest']['range']
        assert bounds[0][1]>.095 and bounds[0][0]>-5.78 and bounds[1][0]<-4.30
        t=b['topology'][foot]
        assert t['nonmanifold_edges']==0 and t['islands']==1 and t['signed_volume']>0
        for key in ('vertices','edges','triangles','polygons'):
            assert p['topology'][foot][key]==t[key]
        for n in ink:
            t=b['topology'][n]
            assert b['materials'][n][:2]==p['materials'][n]
            # Single surface for the painted U. Ten heads and the seat
            # are closed, each with its own return into the casing.
            assert t['islands']==12 and t['nonmanifold_edges']==t['boundary_edges']==38
            assert t['zero_area_faces']==t['inconsistent_winding']==t['zero_length_edges']==0
            assert t['triangles']==edits['sides'][n[-1]]['triangles']==1206
            assert b['uv'][n]['active']=='UV_Base'
    if 'brake_tabs' in rec['modules']:
        plates=['SM_TJ_AirBrake_'+sd for sd in 'LR']
        skin='SM_TJ_Body'
        assert rec['modules']==['brake_tabs'] and not added and changed==[*plates,skin]
        for k in ('face_slots','materials','objects','actions','visibility','owners','transforms',
                  'trees','emission','material_digests','image_materials'):
            assert b[k]==p[k],k
        assert p['topology'][skin]==b['topology'][skin] and delta(p['uv'],b['uv'])==[skin]
        new,old=b['uv'][skin],p['uv'][skin]
        assert old['active']==new['active']=='UV_Base'
        assert [i[0] for i,j in zip(new['layers'],old['layers'],strict=True) if i!=j]==['UV_V10Quarter']
        work=rec['changes']['brake_tabs']
        assert work['body']==76 and work['loops']==84
        assert work['map']['digest']==b['packed']['TJ • V10 • Brake surround']
        for k in plates:
            t=b['topology'][k]
            assert t['nonmanifold_edges']==0 and t['islands']==1 and t['signed_volume']>0
            assert all(v==p['topology'][k][c] for c,v in t.items() if c!='signed_volume')
            assert work[k[-1]]['moved']==56
        assert work['L']==work['R']
    if 'door_join' in rec['modules']:
        assert rec['modules']==['door_join'] and not added
        assert set(b)==set(p) and set(delta(p,b))=={
            'file','source','trees','geometry','material_digests','topology','uv'}
        result=rec['changes']['door_join']
        pieces=['Main'+part for part in ('Door','Leaf','DoorInset','LeafInset',
                                         'DoorEdge','LeafEdge','CoverReturn0')]
        assert changed==result['changed']==sorted('SM_TJ_'+k+'_'+s for k in pieces for s in 'LR')
        assert delta(p['uv'],b['uv'])==['SM_TJ_MainDoor_L','SM_TJ_MainDoor_R']
        assert delta(p['material_digests'],b['material_digests'])==[result['paint']]
        assert result['paint']=='M_TJ_V2Lower_DoorDigits'
        faces=[n for n in changed if 'Edge' not in n]
        assert delta(p['topology'],b['topology'])==faces
        for n in faces:
            t=b['topology'][n]
            assert t['signed_volume']>0 and not t['nonmanifold_edges']
            assert delta(p['topology'][n],t)==['signed_volume']
    motions={k:motion(name,k,refit,bool(stance),new_tread,slide,narrow_bay(b)) for k in ('clean','pair')}
    turn=None
    if set(rec['modules']) & {'nose_rim','nose_rubber','nose_tread','wheel_seat'}:
        turn=read(W/f'tests/{name}-roll.json')
        assert turn['source']==b['source'] and turn['samples']==913
        for side in 'LR':
            wheel=turn['sides'][side]
            assert wheel['max_drift_deg']<.002
            required={'1','599','602'} if new_tread else {'1',*map(str,range(597,603))}
            assert required<=wheel['projections'].keys()
            for xy in wheel['projections'].values():
                assert set(xy)=={'A','B','spot'}
    return dict(saved=b['source'],parent=p['source'],blender=b['blender'],objects=len(b['objects']),
                shared_airframe_maps=bindings,explicit_returns=rolled,packed=len(b['packed']),new_maps={k:v for k,v in b['packed'].items()if p['packed'].get(k)!=v},
                newly_parented=added,changed_geometry=changed,changed_uv=delta(p['uv'],b['uv']),
                mesh_triangle_delta=count(b)-count(p),changed_existing_materials=delta(p['material_digests'],b['material_digests']),
                preserved=dict(actions=len(a['actions']),cabin_objects=len(cabin),cabin_materials=len(finishes),
                               original_packed_images=len(a['packed']),camera=b['scene']['camera']),
                sampled_motion=motions,nose_turn=turn,nose_slide=check52,stance=stance,wing=wing,fin=tail_check(name,b,rec),inlet=inlet,step=step,grille=grille,ledge=ledge,registration=reg,interfaces={key:len(q) for key,q in joints['frames'].items()},
                local_flags=0,open='Image review required. Sampled poses and nominated contacts only. DCS, LOD and export untested.')
if __name__=='__main__':
    name,parent=sys.argv[1:]
    log=review(name,parent)
    path=W/f'tests/{name}-summary.json'
    path.write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n')
    print(log['saved'],log['objects'],'objects',log['mesh_triangle_delta'],'added raw mesh triangles',log['preserved'])
