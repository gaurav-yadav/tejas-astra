"""V91 · Recover the sightline beside the seat and frame the two plain pedals."""
from hashlib import sha256
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-28'),str(HERE.parent/'cockpit-25')]
import arch as prior
import cabin_parts as seat
import pad_edges
import profile_right as profile

V90='31277237ee09398829cac9c55ae7d6a7c77ae39fb969444d4ec1e4dc6724b193'
PARENT=ROOT/'production/evidence/cockpit-25'
SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V90.blend'
APPROVED=prior.previous.APPROVED
P=prior.previous.P
WELLS=tuple(P+'Footwell_'+s for s in 'LR')
NAMES=WELLS+profile.SOFT


def require(ok,message):
    if not ok:
        raise ValueError(f'V91: {message}')


def source():
    parent=json.loads((PARENT/'manifest.json').read_text(encoding='utf8'))
    require(parent['aircraft_sha256']==V90 and parent['v89']==prior.V89 and
            parent['approval']==APPROVED,'V90')
    return parent


def lower_tiles():
    rows=json.loads((HERE/'lower_uv.json').read_text(encoding='utf8'))
    stamp=sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
    require(stamp==seat.SOURCE_TILES['C09'],'lower UVs')
    return rows


def inherited():
    cloth=seat.base_soft()
    seat.cheek.apply(cloth.parts)
    cloth.parts={k:cloth.parts[k] for k in profile.SOFT}
    return cloth


def parts():
    controls,lower=prior.previous.parts()
    tiles=controls.tiles()
    pad_edges.apply(controls)
    require(controls.tiles()==tiles,'unexpected swatch')
    cloth=inherited()
    profile.apply(cloth)
    return controls,lower,cloth


def resolve(records,rim):
    control,lower,interior=prior.resolve(records[:-1],rim)
    previous,now=records[-2:]
    require(now['v90']==previous['aircraft_sha256']==V90,'wrong V90 parent')
    for k in ('v80','v81','v82','v83','v84','v85','v86','v87','v88','v89',
              'approval','phase7','curves','controls_uv','maps','packed_images'):
        require(previous[k]==now[k],k)
    require(set(now['parts'])==set(NAMES),'inventory')
    control=dict(control,parts=dict(control['parts']))
    lower=dict(lower,parts=dict(lower['parts']))
    for name,part in now['parts'].items():
        if name in WELLS:
            table,key,atlas=control,name.removeprefix(P),'C08'
        else:
            table,key,atlas=lower,name,'C09'
        require(part['motion']=='fixed' and part['atlas']==atlas and key in table['parts'],name)
        table['parts'][key]=part
    return control,lower,interior
