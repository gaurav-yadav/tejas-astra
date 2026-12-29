"""Prepare tactile swatches from the ten maps already packed on V84."""
from hashlib import sha256
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'production/MASTER_PLAN.md').is_file())
sys.path[:0]=[str(HERE),str(HERE.parent/'cockpit-15'),str(HERE.parent/'cockpit-12')]
import controls,filters,palette,atlas
import worn,twill,transfer_ink,coating,dial_print


def layout():
    return dict(C08=atlas.pack(atlas.controls().tiles())+[filters.PATCH,filters.TOGGLES]+transfer_ink.NEW+coating.TILES,
                C09=palette.pack())


def author(dest, cloth=1., floor=1.):
    dest=dest.absolute()
    if dest.exists() or dest.resolve()!=dest or not dest.is_relative_to(ROOT/'.research'):
        raise ValueError('Use a fresh folder in the local project study')
    maps=json.loads((ROOT/'production/evidence/cockpit-12/manifest.json').read_text())['maps']
    base=ROOT/'build/Tejas-Mk1-V84/Textures'
    data={}
    for group,rows in layout().items():
        names,pad,edit,tags,strength = (
            (atlas.FILES,atlas.PAD,worn.update,('toe:L','toe:R','heel:L','heel:R'),floor)
            if group=='C08' else
            (palette.FILES,palette.PAD,twill.update,('pan','bolster:L','bolster:R'),cloth))
        new={row[1] for row in transfer_ink.NEW+coating.TILES} if group=='C08' else set()
        if new:
            tags=(*tags,'filters',*sorted(new))
        old=maps[group]
        pack=data[group]=dict(original=old,files={},tiles=rows,pad=pad,changed=tags,added=sorted(new),size=2048,mix=strength)
        pages=[]
        keep=np.ones((2048,2048),bool)
        for name in names:
            path=base/(name+'.png')
            if sha256(path.read_bytes()).hexdigest()!=old[name]:
                raise ValueError('Extract the V84 source maps first')
            with Image.open(path) as img:
                if img.size!=(2048,2048):
                    raise ValueError(path)
                pages.append(np.array(img))
        inherited=keep.copy()
        active=set()
        for kind,tag,x,y,w,h in rows:
            if tag not in tags:
                continue
            if tag in active:
                raise ValueError(tag)
            active.add(tag)
            core=np.s_[y:y+h,x:x+w]
            local=[a[core].copy() for a in pages]
            if tag in ('dialUpper','dialLower'):
                updated=dial_print.mark(tag,local)
            elif tag in ('enamel','sleeve'):
                updated=coating.paint(tag,local)
            elif tag=='filters' or tag in new:
                updated=transfer_ink.mark(tag,local)
            else:
                updated=edit(tag,local,strength)
            border=pad if group=='C08' else 0
            zone=np.s_[y-border:y+h+border,x-border:x+w+border]
            if not keep[zone].all():
                raise ValueError('Overlapping tiles')
            keep[zone]=False
            if tag in new:
                inherited[zone]=False
            for a,changed in zip(pages,updated,strict=True):
                pads=((border,border),(border,border))+((0,0),)*(changed.ndim-2)
                a[zone]=np.pad(changed,pads,mode='edge')
        if active!=set(tags):
            raise ValueError('Check the inherited layout')
        pack['retained_pixels']=int(keep.sum())
        if group=='C08':
            dest.mkdir(parents=True)
        cost=0
        for name,img in zip(names,pages,strict=True):
            src=base/(name+'.png')
            output=dest/src.name
            with Image.open(src) as earlier:
                prior=np.asarray(earlier)
                if not np.array_equal(prior[keep],img[keep]):
                    raise ValueError(name)
                if name=='tj_c08_light' and not np.array_equal(prior,img):
                    raise ValueError('Lamp data')
                if name=='tj_c08_rm' and not np.array_equal(prior[inherited][:,::2],img[inherited][:,::2]):
                    raise ValueError('Constant or metal')
                if name=='tj_c09_surface' and not np.array_equal(prior[...,2],img[...,2]):
                    raise ValueError('Metal')
                if np.array_equal(prior,img):
                    output.write_bytes(src.read_bytes())
                else:
                    Image.fromarray(img).save(output,compress_level=8 if group=='C08' else 7)
            cost+=output.stat().st_size-src.stat().st_size
            pack['files'][name]=sha256(output.read_bytes()).hexdigest()
        print(group,'retained pixels',pack['retained_pixels'],'PNG delta',cost)
    (dest/'layout.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf8')


if __name__=='__main__':
    author(Path(sys.argv[1]),*map(float,sys.argv[2:]))
