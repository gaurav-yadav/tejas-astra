"""V87 fixed cockpit details on the V86 aircraft. No change to the seated eye."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
PARENT=ROOT/'production/evidence/cockpit-17'
SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V86.blend'
V86='abf72bf034697d6729eec80a2603bbe553a9f2f3f9746029f5f2b48380ae0db1'
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-20'),str(HERE.parent/'cockpit-17')]
import cabin_parts as previous
import wallfold,cornerstep,pale

P=previous.station.forms.PREFIX
NAMES=tuple(P+name+'_'+side for name in ('RailInsert','SidePanel') for side in 'LR')
FILES=('tj_c08_controls','tj_c08_rm','tj_c08_height')
PAD=9
PIXELS={'tj_c08_controls':'31a2b5ff28dec2d307c11b221e2218d9e419f69f6a9270adb105543332ee6fc2',
        'tj_c08_rm':'06af77303b6dc3f637ff050078c131161ef1f29b3e5651d661ccef39ba76c2d3',
        'tj_c08_height':'670468c8cc5c5d807d28d2718e60a7878dc0c6bb85fd4f5f53754816722f7d39'}
TILES=(('paint','fold:L',21,1936,956,94),('paint','fold:R',1017,1936,956,94),
       ('paint','lap:L',385,1841,288,64),('paint','lap:R',703,1841,288,64),
       ('paint','barrel',1738,1806,236,94),('paint','shank',1710,405,144,94))


def require(value,reason):
    if not value:
        raise ValueError(f'V87: {reason}')


def prior():
    report=json.loads((PARENT/'manifest.json').read_text(encoding='utf8'))
    require(report['aircraft_sha256']==V86,'V86 source record')
    return report


def layout(rows):
    previous.tables(rows)
    old=rows['C08']
    all_tags={tuple(entry[:2]) for entry in old}
    rects=list(old)
    for k,tag,x,y,w,h in TILES:
        require((k,tag) not in all_tags and x>=PAD and y>=PAD and
                max(x+w,y+h)<=2048-PAD,tag+' bounds')
        for _,other,u,v,a,b in rects:
            require(u+a+PAD*2<=x or x+w+PAD*2<=u or v+b+PAD*2<=y or y+h+PAD*2<=v,
                    (tag,'overlap',other))
        rects.append([k,tag,x,y,w,h])
        all_tags.add((k,tag))
    return rects


def parts():
    controls,lower,seat,cloth=previous.parts()
    old=controls.tiles()
    wallfold.apply(controls)
    cornerstep.apply(controls)
    pale.apply(controls)
    require(controls.tiles()==old|{(k,t) for k,t,*_ in TILES},'different swatches')
    return controls,lower,seat,cloth


def changes(controls):
    return {k:controls.parts[k.removeprefix(P)] for k in NAMES}


def resolve(records,rim):
    """Retain the V86 seat and map history. Replace four fixed groups and three images."""
    controls,lower,interior=previous.resolve(records[:-1],rim)
    parent,now=records[-2:]
    require(now['v86']==parent['aircraft_sha256']==V86,'V86 parent')
    for key in ('v80','v81','v82','v83','v84','v85','phase7','approval','curves'):
        require(now[key]==parent[key],key)
    regions=now['regions']
    old=parent['maps']
    require(regions['original']==old and regions['rgb']==PIXELS and
            regions['tiles']==list(map(list,TILES)) and regions['pixels']==314952,'texture history')
    sheets=now['maps']
    current=sheets['C08']
    require(old.keys()==sheets.keys() and current.keys()==old['C08'].keys()
            and all(sheets[k]==old[k] for k in old if k!='C08'),'other sheets')
    require({k for k,v in current.items() if v!=old['C08'][k]}==set(FILES),'C08 sheets')
    require(set(now['parts'])==set(NAMES),'modified meshes')
    parts=dict(controls['parts'])
    for name,row in now['parts'].items():
        key=name.removeprefix(P)
        require(row['atlas']=='C08' and row['motion']=='fixed' and key in parts,key)
        parts[key]=row
    return dict(controls,parts=parts,maps=current),lower,interior
