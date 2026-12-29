"""Repaint selected C08, C09 and C11 areas. Start with the V85 extraction."""
from hashlib import sha256
from pathlib import Path
import json
import sys
from PIL import Image
import numpy as np

import cabin_parts as record
from cabin_parts import require,ROOT
import finish,rim_maps,seat_atlas
import weave,patina,lap_finish,ink,sidelight


def paint(family,rows,pages):
    """All crops are assigned in image row order. Leave the padded gutters intact."""
    area=record.AREAS[family]
    source=[np.array(page,copy=True) for page in pages]
    dim=640 if family=='C11' else 2048
    mask=np.zeros((dim,dim),dtype=bool)
    active={}
    for kind,tag,x,y,w,h in rows:
        name='wall:'+tag if kind=='wall' else (tag if tag else kind)
        if name not in area:
            continue
        zone=np.s_[y:y+h,x:x+w]
        require(name not in active and not mask[zone].any(),name)
        mask[zone]=True
        before=[page[zone] for page in source]
        if family=='C08':
            change=(ink.adjust(tag,before[0]),)
        elif family=='C11':
            change=patina.adjust(kind,tag,*before)
        elif kind=='bolster':
            change=sidelight.adjust(tag,*before)
        elif tag=='round':
            change=lap_finish.adjust(*before)
        else:
            change=weave.seat(tag,*before)
        counts=[]
        for old,new,page in zip(before,change,pages,strict=True):
            require(old.shape==new.shape and old.dtype==new.dtype and
                    np.array_equal(old[[0,-1]],new[[0,-1]]) and
                    np.array_equal(old[:,[0,-1]],new[:,[0,-1]]),name+' edge')
            counts.append(np.count_nonzero(old!=new,axis=(0,1)).tolist())
            page[zone]=new
        if family=='C08':
            require(sum(counts[0])>0,name+' pigment')
            active[name]=counts
            continue
        require(sum(counts[0]+counts[1])>0 and not counts[1][2],name+' metal')
        if family=='C11':
            require(sum(counts[0])==counts[1][0]==0,name+' pigment or height')
        elif tag!='pan' and kind!='bolster':
            require(counts[1][0]==0 and (tag=='round' or counts[1][1]==0),name+' finish')
        active[name]=counts
    require(set(active)==set(area),'swatch coverage')
    for old,new in zip(source,pages,strict=True):
        require(np.array_equal(old[~mask],new[~mask]),'unrelated artwork')
    return dict(outside=int((~mask).sum()),changed_channels=active)


def author(dest):
    dest=dest.absolute()
    require(dest.resolve()==dest and dest.is_relative_to(ROOT/'.research') and
            not dest.is_symlink() and not dest.exists(),'fresh project study required')
    parent=json.loads((record.PARENT/'manifest.json').read_text(encoding='utf8'))
    require(parent['aircraft_sha256']==record.V85,'V85 record')
    src=ROOT/'build/Tejas-Mk1-V85/Textures'
    all_tiles={**finish.layout(),'C10':list(seat_atlas.layout(record.upper.UpperSeat())),
               'C11':list(rim_maps.layout())}
    record.tables(all_tiles)
    report=dict(tiles=all_tiles,sheets={})
    dest.mkdir(parents=True)
    for family,keys in record.FILES.items():
        prior={k:parent['maps'][family][k] for k in keys}
        require(set(prior)==set(keys),family+' sheets')
        pages=[]
        for key in keys:
            path=src/(key+'.png')
            require(path.resolve()==path and sha256(path.read_bytes()).hexdigest()==prior[key],key)
            with Image.open(path) as im:
                require(im.mode=='RGB',key)
                pages.append(np.array(im))
        result=paint(family,all_tiles[family],pages)
        result.update(original=prior,files={})
        for page,key in zip(pages,keys,strict=True):
            record.exact_page(key,page)
            path=dest/(key+'.png')
            old=src/path.name
            if key=='tj_c11_trim':
                path.write_bytes(old.read_bytes())
            else:
                Image.fromarray(page).save(path,compress_level=8 if family=='C08' else 7)
            with Image.open(path) as im:
                require(np.array_equal(page,np.asarray(im)),key+' decode')
            result['files'][key]=sha256(path.read_bytes()).hexdigest()
            print(key,'delta',path.stat().st_size-old.stat().st_size)
        report['sheets'][family]=result
    record.tile_counts(report['sheets'])
    (dest/'layout.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf8')


if __name__=='__main__':
    author(Path(sys.argv[1]))
