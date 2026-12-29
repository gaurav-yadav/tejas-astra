"""Place six new V87 swatches into blank areas of three V86 C08 sheets."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import numpy as np
from PIL import Image
import flanks as spec
from flanks import require,PAD,FILES
import finish,pigment,finish_port,seat_atlas,rim_maps


def pages():
    tiles={**finish.layout(),'C10':list(seat_atlas.layout(spec.previous.upper.UpperSeat())),
           'C11':list(rim_maps.layout())}
    return tiles,spec.layout(tiles)


def patch(images,tiles):
    reserved=np.zeros((2048,2048),bool)
    marks={}
    for _,tag,x,y,w,h in spec.TILES:
        region=np.s_[y-PAD:y+h+PAD,x-PAD:x+w+PAD]
        require(not reserved[region].any(),tag+' gutters')
        reserved[region]=True
        artwork=pigment.paint(tag) if ':' in tag else finish_port.finish(tag)
        marks[tag]={}
        for name,tile in zip(FILES,artwork,strict=True):
            sheet=images[name]
            extent=(h,w)+sheet.shape[2:]
            require(tile.shape==extent and tile.dtype==np.uint8 and not sheet[region].any(),tag)
            sheet[region]=np.pad(tile,[(PAD,PAD)]*2+[(0,0)]*(tile.ndim-2),mode='edge')
            marks[tag][name]=sha256(tile.tobytes()).hexdigest()
    for k,tag,x,y,w,h in tiles['C08']:
        require(not reserved[y-PAD:y+h+PAD,x-PAD:x+w+PAD].any(),str((k,tag)))
    return reserved,marks


def make(dest):
    dest=dest.absolute()
    require(dest==dest.resolve() and dest.is_relative_to(spec.ROOT/'.research')
            and not dest.exists() and not dest.is_symlink(),'fresh local folder')
    src=spec.ROOT/'build/Tejas-Mk1-V86/Textures'
    prior=spec.prior()['maps']['C08']
    original={}
    for key,digest in prior.items():
        path=src/(key+'.png')
        require(path.is_file() and path==path.resolve() and
                sha256(path.read_bytes()).hexdigest()==digest,key+' source')
        with Image.open(path) as im:
            require(im.size==(2048,2048) and im.mode==('RGB' if key in FILES[:2] else 'L'),key)
            original[key]=np.asarray(im)
    tiles,extended=pages()
    images={k:original[k].copy() for k in FILES}
    reserved,marks=patch(images,tiles)
    light='tj_c08_light'
    require(not original[light][reserved].any(),'illumination on an unused tile')
    report=dict(tiles=tiles,extended=extended,original=prior,files={light:prior[light]},
                pixels=int(reserved.sum()),outside=int((~reserved).sum()),marks=marks,rgb={})
    dest.mkdir(parents=True)
    for key,page in images.items():
        require(np.array_equal(original[key][~reserved],page[~reserved]),key+' outside')
        output=dest/(key+'.png')
        Image.fromarray(page).save(output,compress_level=8)
        with Image.open(output) as im:
            require(np.array_equal(page,np.asarray(im)),key+' decode')
        report['files'][key]=sha256(output.read_bytes()).hexdigest()
        report['rgb'][key]=sha256(page.tobytes()).hexdigest()
        print(key,output.stat().st_size-(src/output.name).stat().st_size,report['rgb'][key])
    dest.joinpath('layout.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',
                                            encoding='utf8')
    print('V87 painted',report['pixels'],'texels, including guards')


if __name__=='__main__':
    make(Path(sys.argv[1]))
