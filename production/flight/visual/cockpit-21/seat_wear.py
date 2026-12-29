"""Repaint the V87 cushion and footwell insert cores with their original UV bounds."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image

import vacant as spec
from vacant import require
import paint_flanks
import pan_stitch,tread


def patch(family,tiles,sheets):
    mask=np.zeros((2048,2048),bool)
    before=[a.copy() for a in sheets]
    counts={}
    for _,tag,x,y,w,h in tiles:
        if tag not in spec.TAGS[family]:
            continue
        bounds=np.s_[y:y+h,x:x+w]
        require(tag not in counts and not mask[bounds].any(),tag+' layout')
        mask[bounds]=True
        old=[page[bounds] for page in before]
        new=tread.adjust(tag,*old) if family=='C08' else pan_stitch.adjust(*old)
        changes=[]
        for a,b,page in zip(old,new,sheets,strict=True):
            require(a.shape==b.shape and a.dtype==b.dtype==np.uint8 and
                    np.array_equal(a[[0,-1]],b[[0,-1]]) and
                    np.array_equal(a[:,[0,-1]],b[:,[0,-1]]),tag+' edge')
            changes.append(np.count_nonzero(a!=b,axis=(0,1)).tolist())
            page[bounds]=b
        require(sum(changes[0]) and changes[1][1] and not changes[1][2],tag+' finish')
        if family=='C08':
            require(changes[1][0]==0,tag+' occlusion')
        counts[tag]=changes
    require(set(counts)==set(spec.TAGS[family]),family+' swatches')
    for a,b in zip(before,sheets,strict=True):
        require(np.array_equal(a[~mask],b[~mask]),family+' unchanged area')
    return dict(outside=int((~mask).sum()),changed_channels=counts)


def make(folder):
    folder=folder.absolute()
    require(folder.resolve()==folder and folder.is_relative_to(spec.ROOT/'.research')
            and not folder.is_symlink() and not folder.exists(),'Choose a fresh study')
    src=spec.ROOT/'build/Tejas-Mk1-V87/Textures'
    pages=spec.source()['maps']
    tables=paint_flanks.pages()[0]
    plan=spec.layout(tables)
    data=dict(tiles=tables,sheets={})
    folder.mkdir(parents=True)
    for family,keys in spec.FILES.items():
        originals={k:pages[family][k] for k in keys}
        images=[]
        for k,v in originals.items():
            path=src/(k+'.png')
            require(path.resolve()==path and sha256(path.read_bytes()).hexdigest()==v,k+' source')
            with Image.open(path) as image:
                require(image.size==(2048,2048) and image.mode=='RGB',k+' dimensions')
                images.append(np.array(image,copy=True))
        report=patch(family,plan[family],images)
        report.update(original=originals,files={},pixels={})
        for key,raw in zip(keys,images,strict=True):
            target=folder/(key+'.png')
            Image.fromarray(raw).save(target,compress_level=9)
            report['files'][key]=sha256(target.read_bytes()).hexdigest()
            report['pixels'][key]=sha256(raw.tobytes()).hexdigest()
            require(report['files'][key]!=originals[key],key+' unchanged')
            print(key,report['pixels'][key])
        data['sheets'][family]=report
        print(family,report['changed_channels'])
    (folder/'layout.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    make(Path(sys.argv[1]))
