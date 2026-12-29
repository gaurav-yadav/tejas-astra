"""V89 · floor and right console details. Retain V88's complete texture set."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-24'),str(HERE.parent/'cockpit-21')]
import vacant as previous
import inner_flange,face_divisions,pan_joint
sys.path.insert(0,str(HERE.parent/'cockpit-07'))
try:
    import assemble as phase7
finally:
    sys.path.pop(0)

APPROVED=phase7.APPROVAL

V88='de51a5a8c5e6fa9568dbc4321b9f121a500a32c9822b3ce127117571e45adcc5'
PARENT=ROOT/'production/evidence/cockpit-21'
SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V88.blend'
P=previous.prior.P
NAMES=tuple(P+t for t in ('Footwell_L','Footwell_R','AftBank_R','SidePanel_R'))
UV='5d6a9b636628231cf8e77e92046f0d496f7751a464ba4249444683c53f47dc50'


def require(ok,why):
    if not ok:
        raise ValueError(f'V89: {why}')


def source():
    parent=json.loads((PARENT/'manifest.json').read_text(encoding='utf8'))
    require(parent['aircraft_sha256']==V88 and parent['v87']==previous.V87,'check V88')
    require(parent['approval']==APPROVED,'front panel approval')
    return parent


def layout():
    # The same 68 C08 regions used by the unchanged V88 sheets. This
    # small UV inventory also lets Blender work without the PNG authoring tools.
    table=json.loads((HERE/'controls_uv.json').read_text(encoding='utf8'))
    require(sha256(json.dumps(table,sort_keys=True).encode()).hexdigest()==UV,'C08 UVs')
    return table


def parts():
    controls,lower,_,_=previous.prior.parts()
    old=controls.tiles()
    lower.parts[previous.BOOT]=previous.shapes()[previous.BOOT]
    pan_joint.apply(controls)
    inner_flange.apply(controls)
    face_divisions.apply(controls)
    require(controls.tiles()==old,'unexpected swatch')
    return controls,lower


def changes(controls):
    return {k:controls.parts[k.removeprefix(P)] for k in NAMES}


def resolve(records,rim):
    control,lower,interior=previous.resolve(records[:-1],rim)
    prior,now=records[-2:]
    require(all(row['approval']==APPROVED for row in records),'approved Phase 7 appearance')
    require(now['v88']==prior['aircraft_sha256']==V88,'wrong V88 parent')
    for k in ('v80','v81','v82','v83','v84','v85','v86','v87','approval','phase7','curves','maps'):
        require(prior[k]==now[k],k)
    require(now['controls_uv']==UV and set(now['parts'])==set(NAMES),'inventory')
    parts=control['parts'].copy()
    for key,part in now['parts'].items():
        local=key.removeprefix(P)
        require(part['motion']=='fixed' and part['atlas']=='C08' and local in parts,local)
        parts[local]=part
    return dict(control,parts=parts),lower,interior
