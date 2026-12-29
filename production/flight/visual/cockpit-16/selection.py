"""Named inventory for a disposable V85 pilot view. Does not select by collection."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
EVIDENCE=ROOT/'production/evidence'
SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V85.blend'
V85='aafbb00e8b1af02cceb84a56c1f1b602c9c5b2cffbb49fc70669ccaa5bbf1cf7'
PILOT_NAMES='f4c29332369962714373193b443310e72087f64dd045c4628e73afa916f963c6'
ART_NAMES='cdf1c6aa35a6f574e01ffc61dc6efeb73800b613a007a619faf46f3bdcb38154'
TYPES_AND_PARENTS='55bae0cfc34389042932aa988bb23edf41f5e0c7659f1a814d13955d6c270b09'
CANOPY='CTRL_TJ_Canopy'
ROOT_OBJECT='TJ • Root'
CAMERA='Review • Eye'
SHOULDERS={'SM_TJ_ShoulderPad_'+side for side in 'LR'}
LEGACY={'SM_TJ_In_'+name for name in ('KeypadButtons','KeyCollars','KeyMarks')}
LEGACY.update('SM_TJ_In_'+part+'_'+place for part in ('Keys','EndCaps')
              for place in ('left','centre','right'))
TYPES={'MESH':184,'CURVE':25,'EMPTY':2,'CAMERA':1}


def require(ok,label):
    if not ok:
        raise ValueError(f'V85 pilot selection: {label}')


def record(path):
    return json.loads(path.read_text(encoding='utf8'))


def stamp(value):
    return sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()


def digest(path):
    require(path.resolve()==path and path.is_file(),path)
    h=sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def roster():
    prior=record(EVIDENCE/'cockpit-07/Pilot07.json')['members']
    require(stamp(sorted(prior))==PILOT_NAMES,'historical membership')
    require(LEGACY<=set(prior) and SHOULDERS.isdisjoint(prior),'invalid membership patch')
    return sorted((set(prior)-LEGACY)|SHOULDERS)


def art():
    """The 50 revised meshes include two C09 straps that were updated in C10."""
    old,lower,upper,revision,current=[record(EVIDENCE/f'cockpit-{i:02d}/manifest.json')
                                      for i in (8,9,10,12,14)]
    require(current['aircraft_sha256']==V85,'aircraft receipt')
    parts={'SM_TJ_In_'+k:dict(item,atlas='C08') for k,item in old['parts'].items()}
    parts.update({k:dict(item,atlas='C09') for k,item in lower['parts'].items()})
    for data in (upper,revision,current):
        parts.update(data['parts'])
    require(Counter(p['atlas'] for p in parts.values())==dict(C08=11,C09=22,C10=15,C11=2),
            'material families')
    require(sum(p['triangles'] for p in parts.values())==162532,'source triangles')
    require(set(parts)<=set(roster()) and SHOULDERS<=set(parts) and
            stamp(sorted(parts))==ART_NAMES,'missing artwork')
    sheets={k+'.png':h for family in current['maps'].values() for k,h in family.items()}
    require(len(sheets)==10,'packed sheets')
    return parts,sheets


def hierarchy(items):
    """Check direct links and transitively preserve the moving rim and its child."""
    require(set(items)==set(roster()) and Counter(x['type'] for x in items.values())==TYPES,
            'asset membership or types')
    parents={k:x['parent'] for k,x in items.items()}
    require(parents[ROOT_OBJECT] is None and parents[CANOPY]==parents[CAMERA]==ROOT_OBJECT,
            'camera or controller unparented')
    moving=[]
    for name,item in items.items():
        parent=name
        visited=set()
        while parent!=ROOT_OBJECT:
            require(parent in items and parent not in visited,('detached or cyclic',name))
            visited.add(parent)
            parent=parents[parent]
        if CANOPY in visited and name!=CANOPY:
            moving.append(name)
    require(len(moving)==23 and Counter(items[k]['type'] for k in moving)==dict(MESH=14,CURVE=9),
            'canopy descendants')
    require(parents['SM_TJ_V1_SillBreaks_R']=='SM_TJ_CapRim_R','nested canopy rim')
    require(stamp({k:(obj['type'],parents[k]) for k,obj in items.items()})==TYPES_AND_PARENTS,
            'parent or type substitution')
    return sorted(moving)


def destination(arg):
    child=Path(arg)
    dest=child if child.is_absolute() else ROOT/child
    require(dest.absolute()==dest.resolve() and not dest.is_symlink() and
            any(dest!=base and dest.is_relative_to(base) for base in (ROOT/'build',ROOT/'.research')),
            'use a fresh directory below build or .research')
    return dest


def check_replay(history,pilot,members):
    """Compare complete replay results with only the discarded neighbors removed."""
    retained=set(members)
    for key in ('centre','throttle'):
        full=history[key]
        expected=dict(full,neighbors=[n for n in full['neighbors'] if n in retained])
        require(pilot[key]==expected,key+' contacts, positions or neighbors')
    require(pilot['studio']==history['studio'],'studio output or framing')
