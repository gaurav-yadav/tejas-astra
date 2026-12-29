"""V86 builds from the verified V85 aircraft and the movable groups already on it."""
from pathlib import Path
from hashlib import sha256
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
PARENT=ROOT/'production/evidence/cockpit-14'
SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V85.blend'
V85='aafbb00e8b1af02cceb84a56c1f1b602c9c5b2cffbb49fc70669ccaa5bbf1cf7'
sys.path[:0]=[str(HERE)]+[str(HERE.parent/f'cockpit-{n:02d}') for n in (18,14,11,10)]
import station,upper
import returns,casing,cheek,upholstery,side_hems,skirt

SOURCE_TILES={
    'C08':'fabc2353e91d3b1baa164eac1f7f89e9cfc80522f92305a9ef4b7998683882bc',
    'C09':'6e6295045a1515bc73be2b9bc1c8389d33192532c09967e1bd3dbe0eaaf94e8c',
    'C10':'14daa7740ef47452186e3a848f60edb6e1d89e487df05b269d1a2cff40d84974',
    'C11':'863efa2713116fe63472597110ec253feed2d27e3c51188bd9fcc0685759c922'}
PANELS=tuple('SM_TJ_In_SidePanel_'+side for side in 'LR')
FITTINGS=PANELS+('SM_TJ_In_AftBank_R',)
HOUSINGS=tuple('SM_TJ_SeatSide_'+side for side in 'LR')
PIPING=tuple('SM_TJ_Lining2_'+side for side in 'LR')
PADS=tuple('SM_TJ_Bolster_'+side for side in 'LR')
HEMS=tuple('SM_TJ_In_SideHem_'+side for side in 'LR')
SOFT=PADS+HEMS
MESHES=FITTINGS+HOUSINGS+SOFT
TAPER=.65
AREAS={'C08':('dialUpper','dialLower'),'C09':('pan','lap:L','lap:R','round','bolster:L','bolster:R'),'C11':('wall:L','wall:R','edge')}
FILES={'C08':('tj_c08_controls',),'C09':('tj_c09_seat','tj_c09_surface'),'C11':('tj_c11_trim','tj_c11_surface')}


def require(ok,label):
    if not ok:
        raise ValueError(f'V86 check failed: {label}')


def tables(tiles):
    require(tiles.keys()==SOURCE_TILES.keys(),'sheet set')
    for k,layout in tiles.items():
        require(sha256(json.dumps(layout,sort_keys=True).encode()).hexdigest()==SOURCE_TILES[k],k)
    return {k:{tuple(row[:2]):tuple(row[2:]) for row in layout}
            for k,layout in tiles.items()}


def base_soft():
    lower=station.geometry.Kit({})
    upholstery.build(lower)
    side_hems.build(lower)
    lower.parts={key:lower.parts[key] for key in SOFT}
    return lower


def parts():
    controls,lower=station.build()
    seat=upper.UpperSeat()
    prior=controls.tiles(),seat.tiles()
    returns.apply(controls)
    skirt.apply(controls)
    casing.apply(seat)
    require((controls.tiles(),seat.tiles())==prior,'unknown swatch')
    cloth=base_soft()
    cheek.apply(cloth.parts)
    return controls,lower,seat,cloth


def patches(controls,seat,cloth):
    return {**{name:controls.parts[name.removeprefix(station.forms.PREFIX)] for name in FITTINGS},
            **{name:seat.parts[name] for name in HOUSINGS},**cloth.parts}


def resolve(records,rim):
    """Reuse the V85 object history. Update only nine fixed meshes and four maps."""
    import lineage
    now=records[-1]
    control,lower,interior=lineage.inventories(records[:-1],rim)
    previous=records[-2]
    require(now['v85']==previous['aircraft_sha256']==V85,'V85 receipt')
    for key in ('v80','v81','v82','v83','v84','phase7','approval'):
        require(previous[key]==now[key],key)
    require(set(now['parts'])==set(MESHES),'mesh list')
    require(tuple(now['curves']['tapered'])==PIPING and now['curves']['middle']==TAPER,
            'piping record')
    # The lower sheet is shared with the upper seat's lap straps. Keep the
    # earlier lower receipt intact for the V83 lookup in transfer_cabin.extract.
    maps={family:dict(row) for family,row in previous['maps'].items()}
    sheets=now['regions']['sheets']
    require(sheets.keys()==FILES.keys(),'texture families')
    for family,names in FILES.items():
        changed=sheets[family]
        require(set(changed['files'])==set(names) and
                changed['original']=={k:maps[family][k] for k in names} and
                set(changed['changed_channels'])==set(AREAS[family]),family)
        for name,digest in changed['files'].items():
            require((maps[family][name]==digest)==(name=='tj_c11_trim'),name)
            maps[family][name]=digest
    require(now['maps']==maps,'inherited maps')
    control=dict(control,parts=dict(control['parts']),maps=maps.pop('C08'))
    interior=dict(interior,parts=dict(interior['parts']),maps=maps)
    lower=dict(lower,parts=dict(lower['parts']))
    for name,row in now['parts'].items():
        key=name.removeprefix(station.forms.PREFIX) if name in FITTINGS else name
        if name in SOFT:
            target,atlas=lower,'C09'
        else:
            target,atlas=(control,'C08') if name in FITTINGS else (interior,'C10')
        require(row['atlas']==atlas and row['motion']=='fixed' and key in target['parts'],key)
        target['parts'][key]=row
    return control,lower,interior


# These signatures bind exact PNG row-order RGB, independently of encoder metadata.
# Repaint with accent.author on the V85 extraction to reproduce the five pages.
RGB={
    'tj_c08_controls':'96bbc6194e869ad38c6045540ce92195dcb1dbd701a2e8a16ee9eb10660bf2ea',
    'tj_c09_seat':'5429f136cddd25b126bce6ff29078577ebfa0bb0321d2b8478a637297a3d3980',
    'tj_c09_surface':'d06b69b4f6e682382663ac037359abaac32a28aaad8954c05398600f1a1e5be1',
    'tj_c11_surface':'ff325c955027fe4dec4d116f985cc8799a6104bef1a634607339fcf7d504f14c',
    'tj_c11_trim':'cec31d7c061393deba439bd1776ac0066a0aad5f72299b3564decc53f8a76c64'}


def exact_page(key,page):
    dim=640 if key.startswith('tj_c11_') else 2048
    require(page.shape==(dim,dim,3) and str(page.dtype)=='uint8' and
            sha256(page.tobytes()).hexdigest()==RGB[key],key+' RGB including seams')


def tile_counts(sheets):
    counts={k:(v['outside'],v['changed_channels']) for k,v in sheets.items()}
    require(sha256(json.dumps(counts,sort_keys=True).encode()).hexdigest()==
            'b7aa9bfa6632b7d44191915e67e1ab6276636ed3cae5744cd380f3edfeee5f56',
            'per-tile change counts')
