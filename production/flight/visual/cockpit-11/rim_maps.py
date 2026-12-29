"""Small paired sheets for the stepped inner ledges."""
import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image
import rim_parts as rim
import enamel

SIZE = 640
PAD = 7
FILES = ('tj_c11_trim','tj_c11_surface')
COLORS = ('seal','rubber','edge','alloy','return','recess','charcoal','rib')


def layout():
    for i,side in enumerate('LR'):
        yield ('wall',side,PAD+220*i,PAD,204,604)
    for i,kind in enumerate(COLORS):
        yield (kind,None,447,PAD+i*80,178,65)


def paint(folder):
    folder = folder.absolute()
    if folder.resolve()!=folder or not folder.is_relative_to(rim.upper.ROOT/'.research'):
        raise ValueError('Use a new local folder')
    tiles = list(layout())
    pages = [np.zeros((SIZE,SIZE,3),dtype='uint8') for _ in FILES]
    for kind,key,x,y,w,h in tiles:
        for page,field in zip(pages,enamel.sample(kind,key,w,h),strict=True):
            page[y-PAD:y+h+PAD,x-PAD:x+w+PAD] = np.pad(field,((PAD,PAD),(PAD,PAD),(0,0)),mode='edge')
    folder.mkdir(parents=True,exist_ok=False)
    hashes = {}
    for name,page in zip(FILES,pages,strict=True):
        path = folder/(name+'.png')
        Image.fromarray(page).save(path,compress_level=7)
        hashes[name] = sha256(path.read_bytes()).hexdigest()
    data = dict(size=SIZE,pad=PAD,tiles=tiles,files=hashes)
    (folder/'layout.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print('C11',len(tiles),'swatches')


if __name__=='__main__':
    paint(Path(sys.argv[1]))
