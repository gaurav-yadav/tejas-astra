"""V92 · Clear the left display keys and temper the right toggle highlights."""
from hashlib import sha256
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-30'),str(HERE.parent/'cockpit-27')]
import sight as prior
import port_fit,tips

V91='95d546b3d77bbd29084cbce1bfca8a8e5111e7c0c70323dafd0088f04aa70758'
SOURCE=ROOT/'production/art/Tejas-Mk1/Tejas-Mk1-V91.blend'
PARENT=ROOT/'production/evidence/cockpit-27'
APPROVED=prior.APPROVED
P=prior.P
NAMES=(P+port_fit.NAME,P+tips.NAME)
FILES=('tj_c08_controls','tj_c08_rm','tj_c08_height')
PAD=tips.PAD
TILES=(tips.TILE,)
PNG={'tj_c08_controls':'f214fb8e50c4194e1d493c51f634830e1e8951fdcd97486b8db107f9827cafe6',
     'tj_c08_height':'fd2f63e39b668235cfefa4b111dc16b0565b43e0ea9d2f6a9a272cf4bcbe16f8',
     'tj_c08_rm':'c0d7c29da58ee685adea09e32c9b91a7ee098066f3bc308002bdc0ccdfacaeed'}
PIXELS={'tj_c08_controls':'cc4333c3247643c799a7dee3493ef23f8bb641d59f0d7164ecbbe8f97d49bd29',
        'tj_c08_rm':'290fe76a7bfd52d0f864761c4df1b0e2c7b6c76e07a8c206ab35dbd65fae96d3',
        'tj_c08_height':'a5278abb2fc3193bba3668e6c7f8661622c0a25406b35644acdf27a8d8adaff2'}


def require(ok,key):
    if not ok:
        raise ValueError(f'V92: {key}')


def source():
    record=json.loads((PARENT/'manifest.json').read_text(encoding='utf8'))
    require(record['aircraft_sha256']==V91 and record['v90']==prior.V90 and
            record['approval']==APPROVED and record['controls_uv']==prior.prior.previous.UV,'source')
    return record


def layout():
    rows=prior.prior.previous.layout()
    _,_,x,y,w,h=tips.TILE
    for k,t,a,b,s,d in rows:
        require(a+s+2*PAD<=x or x+w+2*PAD<=a or b+d+2*PAD<=y or y+h+2*PAD<=b,(k,t))
    require(min(x,y)>=PAD and max(x+w,y+h)<=2048-PAD,'tile size')
    return rows+[list(tips.TILE)]


def layout_hash():
    return sha256(json.dumps(layout(),sort_keys=True).encode()).hexdigest()


def parts():
    controls,lower,_=prior.parts()
    before=controls.tiles()
    port_fit.adjust(controls)
    tips.apply(controls)
    require(controls.tiles()==before|{tips.TILE[:2]},'swatches')
    return controls,lower


def resolve(records,rim):
    control,lower,interior=prior.resolve(records[:-1],rim)
    parent,now=records[-2:]
    require(now['v91']==parent['aircraft_sha256']==V91,'V91 input')
    for k in ('v80','v81','v82','v83','v84','v85','v86','v87','v88','v89','v90',
              'phase7','approval','curves','packed_images'):
        require(now[k]==parent[k],k)
    region=now['regions']
    require(now['controls_uv']==layout_hash() and region['tiles']==[list(tips.TILE)] and
            region['pixels']==144**2 and region['rgb']==PIXELS,'UV receipt')
    old,new=parent['maps'],now['maps']
    require(region['original']==old and new.keys()==old.keys() and
            all(new[k]==old[k] for k in old if k!='C08'),'prior pages')
    require(new['C08']==old['C08']|PNG and
            {k for k in new['C08'] if new['C08'][k]!=old['C08'][k]}==set(FILES),'new pages')
    require(set(now['parts'])==set(NAMES),'active parts')
    rows=dict(control['parts'])
    for name,record in now['parts'].items():
        tag=name.removeprefix(P)
        require(record['motion']=='fixed' and record['atlas']=='C08' and tag in rows,name)
        for key in ('vertices','faces','loops','triangles'):
            require(record[key]==rows[tag][key],(tag,key))
        rows[tag]=record
    return dict(control,parts=rows,maps=new['C08']),lower,interior
