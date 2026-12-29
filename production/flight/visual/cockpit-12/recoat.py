"""Repaint eight C08 regions and put two new inserts in empty space."""
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE),str(HERE.parent/'cockpit-13'),str(HERE.parent/'cockpit-09'),
                str(HERE.parent/'cockpit-08')]
import atlas
import palette
import rubber
import markings
import filters


def author(folder, feet=1., plates=1.):
    folder = folder.absolute()
    if folder.resolve()!=folder or not folder.is_relative_to(ROOT/'.research'):
        raise ValueError('Choose an unused folder beneath .research')
    orig = ROOT/'build/Tejas-Mk1-V83/Textures'
    expected = json.loads((ROOT/'production/evidence/cockpit-08/manifest.json').read_text())['maps']
    layout = atlas.pack(atlas.controls().tiles())
    size,pad = atlas.SIZE,atlas.PAD
    pages = []
    for key in atlas.FILES:
        path = orig/(key+'.png')
        if sha256(path.read_bytes()).hexdigest()!=expected[key]:
            raise ValueError('Extract the V83 maps first')
        with Image.open(path) as img:
            if img.size!=(size,size):
                raise ValueError(key)
            pages.append(np.array(img))
    keep = np.ones((size,size),bool)
    changed = []
    for kind,tag,x,y,w,h in layout:
        mop = tag and tag.startswith(('toe:','heel:'))
        rub = tag in markings.GROUPS
        if not (mop or rub):
            continue
        local = tuple(im[y:y+h,x:x+w] for im in pages)
        new = rubber.update(tag,local,feet) if mop else markings.refine(kind,tag,local,plates)
        if not np.array_equal(local[1][...,[0,2]],new[1][...,[0,2]]) or not np.array_equal(local[2],new[2]):
            raise ValueError('Changed metal, constant channel or light')
        changed.append((kind,tag))
        keep[y-pad:y+h+pad,x-pad:x+w+pad] = False
        for im,data in zip(pages,new,strict=True):
            # Keep the original channels compact while preserving unedited areas.
            if im is pages[0] or im is pages[1]:
                data=(np.rint(data/2.)*2.).clip(0,255).astype('uint8')
            elif im is pages[3]:
                data=(np.rint(data/4.)*4.).clip(0,255).astype('uint8')
            margin = [(pad,pad),(pad,pad)] + ([(0,0)] if data.ndim==3 else [])
            im[y-pad:y+h+pad,x-pad:x+w+pad] = np.pad(data,margin,mode='edge')
    if len(changed)!=8:
        raise ValueError('C08 layout changed')
    active = np.ones_like(keep)
    extra = []
    for patch,art in ((filters.PATCH,filters.artwork),(filters.TOGGLES,filters.surround)):
        kind,tag,x,y,w,h = patch
        area = np.s_[y-pad:y+h+pad,x-pad:x+w+pad]
        if (x<pad or x+w+pad>size or y<pad or y+h+pad>size or
                any(x<w0+x0+2*pad and x+w+2*pad>x0 and y<h0+y0+2*pad and
                    y+h+2*pad>y0 for _,_,x0,y0,w0,h0 in layout)):
            raise ValueError('Panel swatch overlaps an existing tile or margin')
        active[area] = keep[area] = False
        layout.append(patch)
        extra.append(patch)
        for im,data in zip(pages,art(),strict=True):
            if np.any(im[area]):
                raise ValueError('Expected untouched background for the filter patch')
            if im is not pages[2]:
                step = 4 if im is pages[3] else 2
                data = np.rint(data/step).clip(0,255/step)*step
            margin = [(pad,pad),(pad,pad)] + ([(0,0)] if data.ndim==3 else [])
            im[area] = np.pad(data.astype('uint8'),margin,mode='edge')
    folder.mkdir(parents=True,exist_ok=False)
    hashes = {}
    for key,im in zip(atlas.FILES,pages,strict=True):
        target=folder/(key+'.png')
        with Image.open(orig/target.name) as earlier:
            old=np.asarray(earlier)
            if not np.array_equal(old[keep],im[keep]):
                raise ValueError('Pixels outside the work areas changed')
            if key=='tj_c08_rm':
                if not np.array_equal(old[active][:,::2],im[active][:,::2]):
                    raise ValueError('Metallic or constant channel changed')
        if key=='tj_c08_light':
            if not np.array_equal(im,old):
                raise ValueError('Light map changed')
            target.write_bytes((orig/target.name).read_bytes())
        else:
            Image.fromarray(im).save(target,compress_level=8)
        hashes[key] = sha256(target.read_bytes()).hexdigest()
    info = dict(size=size,pad=pad,tiles=layout,files=hashes,original=expected,modified=changed,
                retained_pixels=int(keep.sum()),added=extra,lower=palette.pack())
    (folder/'layout.json').write_text(json.dumps(info,indent=2)+'\n')
    print('Foot and console swatches',len(changed),'retained pixels',int(keep.sum()))


if __name__=='__main__':
    author(Path(sys.argv[1]))
