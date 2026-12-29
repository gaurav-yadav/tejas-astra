"""Revise three reviewed upholstery swatches in the lower atlas, leaving the rest identical."""
from hashlib import sha256
from pathlib import Path
import json

import numpy as np
from PIL import Image
import palette
import lower_nap

FACES = {('olive','pan'),('bolster','bolster:L'),('bolster','bolster:R')}


def make(folder,root):
    # Work directly from the approved packed images extracted by C09 transfer.py.
    source = root/'build/Tejas-Mk1-V82/Textures'
    original = json.loads((root/'production/evidence/cockpit-09/manifest.json').read_text())['maps']
    paths = [source/(key+'.png') for key in palette.FILES]
    maps = []
    for path in paths:
        if sha256(path.read_bytes()).hexdigest()!=original[path.stem]:
            raise ValueError('Extract the correct V82 control maps first')
        with Image.open(path) as image:
            if image.mode!='RGB' or image.size!=(palette.SIZE,palette.SIZE):
                raise ValueError('Wrong parent swatch sheet')
            maps.append(np.array(image))
    keep = np.ones((palette.SIZE,)*2,dtype=bool)
    tiles = palette.pack()
    new = set()
    pad = palette.PAD
    for kind,tag,x,y,w,h in tiles:
        if (kind,tag) not in FACES:
            continue
        new.add((kind,tag))
        area = np.s_[y-pad:y+h+pad,x-pad:x+w+pad]
        keep[area] = False
        for atlas,field in zip(maps,lower_nap.sample(kind,tag,w,h),strict=True):
            atlas[area] = np.pad(field,((pad,pad),(pad,pad),(0,0)),mode='edge')
    if new!=FACES:
        raise ValueError('Missing upholstery swatches')
    for kind,tag,x,y,w,h in tiles:
        if (kind,tag) not in FACES and not keep[y-pad:y+h+pad,x-pad:x+w+pad].all():
            raise ValueError('Neighbouring swatch overwritten')
    folder.mkdir(exist_ok=False)
    records,unchanged = {},{}
    for path,arr in zip(paths,maps,strict=True):
        dest = folder/path.name
        Image.fromarray(arr).save(dest,compress_level=7)
        with Image.open(path) as ref, Image.open(dest) as check:
            original_bytes = np.asarray(ref)[keep].tobytes()
            if np.asarray(check)[keep].tobytes()!=original_bytes:
                raise ValueError('Protected pixels changed')
        records[path.stem] = sha256(dest.read_bytes()).hexdigest()
        unchanged[path.stem] = sha256(original_bytes).hexdigest()
    data = dict(size=palette.SIZE,files=records,tiles=tiles,original=original,
                retained_pixels=int(keep.sum()),retained_sha256=unchanged,modified=sorted(new))
    (folder/'layout.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
