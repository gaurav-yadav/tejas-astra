"""C10 upper-seat texture study. Paired sRGB and height / roughness / metal maps."""
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image
import upper
import cloth
import nap
import palette

SIZE, PAD = 1024, 7
FILES = ('tj_c10_back','tj_c10_surface')
DYES = {
    'olive':(54,55,48),'piping':(64,66,59),'thread':(88,86,74),
    'binding':(48,51,47),'webbing':(59,60,55),'webedge':(46,48,43)
}


def layout(kit):
    # Top and lower runs share the same pixel scale between left and right.
    special = {
        'head':(478,348),'back':(500,344),
        'pad:L':(170,300),'pad:R':(170,300),'neck:L':(136,310),'neck:R':(136,310),
        'slot':(72,72)
    }
    rows = []
    for kind,tag in sorted(kit.tiles(),key=lambda k:(-(special.get(k[1],(116,116))[1]),*map(str,k))):
        w,h = special.get(tag,(116,116))
        for row in rows:
            if row[0]+2*PAD+w<=SIZE and h+2*PAD<=row[2]:
                break
        else:
            row = [0,sum(r[2] for r in rows),h+2*PAD]
            if row[1]+row[2]>SIZE:
                raise ValueError('Seat swatches exceed page')
            rows.append(row)
        yield (kind,tag,row[0]+PAD,row[1]+PAD,w,h)
        row[0] += w+2*PAD


def fabric(kind,tag,w,h):
    a,r,z,m = cloth.sample(kind,tag,w,h)
    y,x = np.indices((h,w),dtype='f')
    u,v = (x+.5)/w,(y+.5)/h
    target = DYES[kind]
    if tag=='head':
        target = (61,60,52)
    if tag and tag.startswith('pad:'):
        target = (59,62,51)
    c = a.astype('f')+np.subtract(target,cloth._YARNS[kind][0])
    if kind in ('olive','binding'):
        # Upholstery has a much shorter nap than webbing. Vary the dye at
        # several scales without lining the specks up in a square grid.
        colour,relief,rough = nap.texture(tag,w,h)
        c = target + (c-target)*.14 + colour[...,None]
        r = 202+(r.astype('f')-202)*.27 + rough
        z = 128+(z.astype('f')-128)*.18 + relief
    elif kind in ('webbing','webedge'):
        c = target+(c-target)*.72
        z = 128+(z.astype('f')-128)*.76
    # Directional rub and light bunching on fabric. Avoid a plate-like
    # border and keep the dark rolled sides close in tone to the face.
    if tag in ('head','back'):
        nu = u-.5
        wear = np.exp(-((nu/(.31 if tag=='head' else .12))**2+((v-.54)/.37)**2))
        c += wear[...,None]*np.array([4.6,4.3,3.5])
        r = r.astype('f')-wear*12
        if tag=='head':
            side = np.minimum(u,1-u)
            slack = np.sin(71*v+7*u+np.sin(37*v+u))+np.sin(111*v+u*4)*.5
            light = np.exp(-(side/.164)**2)*slack
            c += light[...,None]*2.8
            z = z.astype('f')+light*6
        else:
            # The vertical stitch fades before reaching either rolled end.
            long_seam = np.exp(-((abs(nu)-.065+.00075*np.sin(v*32))/.0021)**2)
            long_seam *= np.clip((.452-abs(v-.5))*16,0,1)
            c += (long_seam*(12*(np.sin(352*v)>.1)-5))[...,None]
            z -= long_seam*16
    if tag and tag.startswith('neck:'):
        # Folded hems at the two exposed ends. Run two interrupted returns.
        q = np.minimum(v,1-v)*h
        fold = np.maximum(np.exp(-((q-5)/1.27)**2),np.exp(-((q-11)/1.2)**2))
        seams = fold*(np.clip(np.cos(101*u)*.8+.45,0,1)*14-4)
        c += seams[...,None]
        z = z.astype('f')+seams-5*fold
    return palette.quantise(c,3),palette.quantise(np.stack((z,r,m),axis=-1),4)


def paint(folder):
    folder = folder.absolute()
    if folder.resolve()!=folder or not folder.is_relative_to(upper.ROOT/'.research'):
        raise ValueError('Choose a new local scratch folder')
    kit = upper.UpperSeat()
    tiles = list(layout(kit))
    arrays = [np.zeros((SIZE,SIZE,3),dtype='uint8') for _ in FILES]
    for kind,tag,x,y,w,h in tiles:
        source = fabric if kind in DYES else palette.sample
        fields = source(kind,tag,w,h)
        if kind in ('steel','gunmetal') and tag is None:
            # Dull steel on exposed rollers. Preserve the slot contrast on screws.
            rgb,data = fields
            dye,matte = (.676,65) if kind=='steel' else (.935,14)
            rgb = palette.quantise(rgb.astype('f')*dye,3)
            data[...,1] = palette.quantise(data[...,1].astype('f')+matte,4)
            fields = rgb,data
        for field,output in zip(fields,arrays,strict=True):
            output[y-PAD:y+h+PAD,x-PAD:x+w+PAD] = np.pad(field,((PAD,PAD),(PAD,PAD),(0,0)),mode='edge')
    folder.mkdir(parents=True,exist_ok=False)
    hashes = {}
    for name,arr in zip(FILES,arrays,strict=True):
        dst = folder/(name+'.png')
        Image.fromarray(arr).save(dst,compress_level=7)
        hashes[name] = sha256(dst.read_bytes()).hexdigest()
    info = dict(size=SIZE,pad=PAD,tiles=tiles,files=hashes)
    (folder/'layout.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
    import seat_cover
    seat_cover.make(folder/'lower',upper.ROOT)
    print('C10 swatches',len(tiles),'and three lower fabric swatches')


if __name__=='__main__':
    paint(Path(sys.argv[1]))
