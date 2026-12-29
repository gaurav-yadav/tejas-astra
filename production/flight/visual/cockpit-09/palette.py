"""Paint V82 seat and handgrip textures. No photographs or typefaces required."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import geometry
import cloth
import atlas  # C08 hardware, shared screw heads and flight-deck paint

SIZE, PAD = 2048, 10
FILES = ('tj_c09_seat','tj_c09_surface')
CLOTH = ['olive','bolster','seam','piping','thread','binding','webedge']
STOCK = ['paint','black','cap','rubber','steel']
FINISH = {
    # Similar substrate, sRGB tint, roughness shift in bytes.
    'graphite': ('cap', (62,68,72), 8),
    'oxide': ('frame', (47,52,54), -4),
    'blue': ('cap', (54,100,122), -9),
    'gunmetal': ('darkmetal', (90,96,96), 10),
    'gasket': ('rubber', (30,33,34), 7),
    'palm': ('rubber', (49,53,54), -6),
}


def rectangles():
    sizes = {(kind,None): (160,160) for kind in CLOTH+STOCK+list(FINISH)}
    sizes.update({('olive','pan'):(896,576),
                  ('binding','braid'):(144,768),
                  ('black','round'):(296,296),
                  ('steel','slot'):(112,112),
                  ('steel','fastener'):(112,112),
                  ('gunmetal','slot'):(112,112),
                  ('rubber','fold'):(416,192),
                  ('paint',None):(256,256),
                  ('palm',None):(288,224),
                  ('cap',None):(240,200)})
    for side in 'LR':
        sizes[('bolster','bolster:'+side)] = (704,512)
        sizes[('webbing','web:'+side)] = (240,896)
        sizes[('webbing','lap:'+side)] = (160,464)
    return sizes


def pack():
    skyline = np.zeros(SIZE,dtype=np.int32)
    packed = []
    for (kind,key),(w,h) in sorted(rectangles().items(),key=lambda item:-max(item[1])):
        span = w+2*PAD
        tops = np.lib.stride_tricks.sliding_window_view(skyline,span).max(axis=1)
        x = int(tops.argmin())
        y = int(tops[x])
        end = y+h+2*PAD
        if end>SIZE:
            raise ValueError('C09 swatches do not fit')
        skyline[x:x+span] = end
        packed.append((kind,key,x+PAD,y+PAD,w,h))
    return packed


def quantise(field,step):
    return np.clip(np.rint(field.astype('f')/step)*step,0,255).astype('uint8')


def cord(w,h):
    # Wrap the visible fabric around the bent tube. Both sides of the long UV seam match.
    u,v = np.meshgrid(np.linspace(0.,1.,w,dtype='f'),np.linspace(1.,0.,h,dtype='f'))
    angle = 2*np.pi
    wave = .021*np.sin(angle*7*v) + .013*np.cos(angle*(3*u-4*v))
    turn = np.cos(angle*(6*v+u-.52+wave))
    yellow = np.clip((.29-turn)*7+.5,0,1)
    buff = np.array([208,156,45])
    carbon = np.array([33,32,29])
    colour = carbon+(buff-carbon)*yellow[...,None]
    weave = np.cos(angle*(22*u+79*v+wave*8))*np.cos(angle*(14*u-49*v-wave*8))
    speck = np.random.default_rng(2409).normal(size=(h,w)).astype('f')
    speck[:,-1] = speck[:,0]
    grain = 6*weave + 4*speck + 4*np.cos(angle*(3*u+1.4*v))
    age = (1 - .18*(abs(v-.5)*2)**4)
    colour = colour*age[...,None]+grain[...,None]
    height = 128+13*weave+5*speck+12*(yellow-.5)
    rough = 163+2.1*speck+3*grain
    return quantise(colour,3),quantise(np.stack((height,rough,np.zeros_like(rough)),axis=-1),4)


def roundel(w,h):
    # Vacant trim, painted index and fragmentary face marks. No guessed seat procedures.
    image = Image.new('L',(w*3,h*3))
    ink = ImageDraw.Draw(image)
    f = ImageFont.load_default(size=round(h*.26))
    size = 3*w
    def circle(x,y,r,v):
        ink.ellipse(tuple(round(p*size) for p in (x-r,y-r,x+r,y+r)),fill=v)
    ink.text((size*.5,size*.34),'PUSH BUTTON',font=f,anchor='mm',fill=239)
    ink.polygon([(size*.43,size*.185),(size*.5,size*.082),(size*.57,size*.185)],fill=227)
    for t in np.linspace(.15,.85,17):
        theta = t*np.pi
        x,y = np.cos(theta),np.sin(theta)
        a = .414 if abs(t-.5)<.02 else .38
        ink.line(((.5+.313*x)*size,(.45+.313*y)*size,
                  (.5+a*x)*size,(.45+a*y)*size),fill=223,width=round(size*.016))
    circle(.5,.519,.079,158)
    circle(.5,.519,.056,0)
    circle(.5,.519,.014,208)
    field = np.asarray(image.resize((w,h), Image.Resampling.LANCZOS),dtype='f')/255
    pattern = np.random.default_rng(82).normal(size=(h,w)).astype('f')
    light = field.clip(0,1)*np.clip(.96+pattern*.095,0,1)
    tone = np.array([25,26,26])+light[...,None]*np.array([190,185,161])+pattern[...,None]*2
    finish = np.stack((128+light*6+pattern,126+light*14+pattern*4,np.zeros_like(field)),axis=-1)
    return quantise(tone,3),quantise(finish,4)


def sample(kind,key,w,h):
    if key=='braid':
        return cord(w,h)
    if key=='round':
        return roundel(w,h)
    if kind in CLOTH or kind=='webbing':
        colour,rough,height,metal = cloth.sample(kind,key,w,h)
    else:
        base,tint,shift = FINISH.get(kind,(kind,None,0))
        colour,rm,_,height = atlas.sample(base,key if key in ('slot','fastener') else None,w,h)
        rough,metal = rm[...,1],rm[...,2]
        if tint:
            colour = colour.astype('f')+np.subtract(tint,atlas.SWATCH[base][0])
            rough = rough.astype('f')+shift
        if key=='fold':
            # A subdued brushed rubber surface, creases come from the mesh.
            colour = colour.astype('f')-6
            rough = rough.astype('f')+14
    if kind=='cap':
        colour = colour.astype('f') + [-6,-6,-5]
        rough = rough.astype('f') - 19
    if kind=='palm':
        colour = colour.astype('f') + [-5,-4,0]
        rough = rough.astype('f') - 11
    if kind=='oxide':
        colour = colour.astype('f') + [-11,-11,-7]
    # Surface red is height for Blender. It is NOT occlusion or a ready DCS map.
    return quantise(colour,3),quantise(np.stack((height,rough,metal),axis=-1),4)


def author(folder):
    folder = folder.absolute()
    if folder.resolve()!=folder or not folder.is_relative_to(geometry.ROOT/'.research'):
        raise ValueError('Use a fresh .research subfolder in this project')
    folder.mkdir(parents=True,exist_ok=False)
    layout = pack()
    maps = [np.zeros((SIZE,SIZE,3),dtype='uint8') for _ in FILES]
    for kind,key,x,y,w,h in layout:
        for out,field in zip(maps,sample(kind,key,w,h),strict=True):
            out[y-PAD:y+h+PAD,x-PAD:x+w+PAD] = np.pad(field,((PAD,PAD),(PAD,PAD),(0,0)),mode='edge')
    hashes = {}
    for key,field in zip(FILES,maps,strict=True):
        dest = folder/(key+'.png')
        Image.fromarray(field).save(dest,compress_level=7)
        hashes[key] = sha256(dest.read_bytes()).hexdigest()
    (folder/'layout.json').write_text(json.dumps(dict(size=SIZE,pad=PAD,tiles=layout,
        files=hashes),indent=2)+'\n',encoding='utf8')
    print('C09 artwork',len(layout),'swatches,',len(maps),'maps',flush=True)


if __name__=='__main__':
    author(Path(sys.argv[1]))
