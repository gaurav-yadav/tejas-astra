"""V88 seat, footwell and gaiter study based on the complete V87."""
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-22'),str(HERE.parent/'cockpit-19')]
import flanks as prior
import keeper

SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V87.blend'
PARENT=ROOT/'production/evidence/cockpit-19'
V87='e5301ad23a6dfdcdded2e24affce2bfefe73035ae2f21d74a76c3de57050a404'
FILES={'C08':('tj_c08_controls','tj_c08_rm'),'C09':('tj_c09_seat','tj_c09_surface')}
TAGS={'C08':('toe:L','toe:R','heel:L','heel:R'),'C09':('pan',)}
TAB=prior.previous.upper.LAP[0]
BOOT=prior.previous.station.supple.NAME
NAMES=(TAB,BOOT)
PIXELS={'tj_c08_controls':'35ff1357a95588cb721b80afa58b39a1d8c607a98500a4985fc00baa0b061c4e',
        'tj_c08_rm':'4b944a8b3438638c146b672302d27e3509e13b068921ba41613deab4979833d7',
        'tj_c09_seat':'e6a3fc4d28f02c29d9db17f3aed58eceacf80e42767af0ea77623ca2f8073b40',
        'tj_c09_surface':'b7c31a9e2ad40833125afa63f211a1d0e7c416209fe2df8124c1f7894d8edd16'}


def require(ok,detail):
    if not ok:
        raise ValueError(f'V88: {detail}')


def source():
    data=json.loads((PARENT/'manifest.json').read_text(encoding='utf8'))
    require(data['aircraft_sha256']==V87 and data['v86']==prior.V86,'Check V87')
    return data


def layout(tiles):
    prior.previous.tables(tiles)
    return {'C08':prior.layout(tiles),'C09':tiles['C09']}


def shapes(amount=1.):
    from drape import boot
    lap=prior.previous.upper.lap()
    keeper.apply(lap)
    return {TAB:lap.parts[TAB], BOOT:boot(amount)}


def resolve(records,rim):
    """Load V87 first. The lap record was reassigned to the upper seat in V83."""
    control,lower,interior=prior.resolve(records[:-1],rim)
    parent,now=records[-2:]
    require(now['v87']==parent['aircraft_sha256']==V87,'wrong V87 parent')
    for key in ('v80','v81','v82','v83','v84','v85','v86','phase7','approval','curves'):
        require(now[key]==parent[key],key)
    require(set(now['parts'])==set(NAMES) and all(
        p['motion']=='fixed' and p['atlas']=='C09' for p in now['parts'].values()),'parts')
    require(now['regions']['original']==parent['maps'],'source maps')
    sheets=now['regions']['sheets']
    maps={k:v.copy() for k,v in parent['maps'].items()}
    require(sheets.keys()==FILES.keys(),'texture families')
    for family,keys in FILES.items():
        entry=sheets[family]
        originals={k:maps[family][k] for k in keys}
        require(entry['original']==originals and entry['files'].keys()==originals.keys()
                and all(entry['files'][k]!=v for k,v in originals.items())
                and set(entry['changed_channels'])==set(TAGS[family]),family+' transfer')
        require(entry['pixels']=={k:PIXELS[k] for k in keys},family+' RGB')
        for tag,(colour,surface) in entry['changed_channels'].items():
            require(len(colour)==len(surface)==3 and all(n>0 for n in colour)
                    and surface[1]>0 and surface[2]==0 and
                    (surface[0]==0 if family=='C08' else surface[0]>0),tag+' channels')
        maps[family].update(entry['files'])
    require(now['maps']==maps,'map receipt')
    control=dict(control,maps=maps.pop('C08'))
    # transfer_cabin takes both lap ends from the V83 interior record, even
    # though they use the C09 material. Keep lower.maps for historical checks.
    lower=dict(lower,parts={**lower['parts'],BOOT:now['parts'][BOOT]})
    interior=dict(interior,parts={**interior['parts'],TAB:now['parts'][TAB]},maps=maps)
    return control,lower,interior
