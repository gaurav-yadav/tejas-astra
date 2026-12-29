"""Author the C08 control artwork, surface data and light mask from blank swatches.

No photographs, source renders or installed DCS files are inputs. Requires the
project Python with NumPy and Pillow. The Blender build packs the four outputs.
"""
from hashlib import sha256
from pathlib import Path
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from forms import controls

SIZE = 2048
PAD = 9
FILES = ('tj_c08_controls', 'tj_c08_rm', 'tj_c08_light', 'tj_c08_height')
# sRGB art swatches, roughness, metal fraction. These are visual choices.
SWATCH = {
    'paint':     ((133,146,154), .54,.06),
    'frame':     ((67,78,89), .52,.10),
    'panel':     ((46,52,56), .57,.02),
    'cap':       ((52,58,63), .445,.015),
    'black':     ((25,30,34), .655,0.),
    'rubber':    ((43,48,51), .63,0.),
    'darkmetal': ((83,92,96), .435,.66),
    'steel':     ((168,174,171), .34,.83),
    'ivory':     ((203,200,179), .48,0.),
    'red':       ((144,43,32), .415,.0),
    'teal':      ((48,103,97), .49,.02),
    'amber':     ((204,151,65), .43,0.),
    'index':     ((191,190,167),.51,0.),
}


def dimensions(kind, mark):
    if not mark:
        return (208,208) if kind in ('panel','rubber','darkmetal','frame','cap') else (128,128)
    family = mark.split(':')[0]
    if family=='group':
        return {'group:LOCAL':(224,132), 'group:LIGHT':(280,112),
                'group:MODE':(144,234),'group:INTEGRAL':(226,296),
                'group:DISPLAY':(306,217),'group:DISPLAY-WIDE':(326,122),'group:LIGHTS':(256,192)}[mark]
    return {'toe':(348,354),'heel':(288,472),'palm':(848,456),'text':(180,62),
            'fastener':(72,72),'slot':(72,72),'stripe':(96,96),'key':(158,132),
            'lit':(158,132),'rail':(80,540),'scale':(240,240),'index':(152,152),
            'groove':(72,210),'cheek':(270,264)}[family]


def pack(tiles):
    """Descending-height shelves. Leave independent mip gutters on every side."""
    shelves=[]
    result=[]
    for kind, mark in sorted(tiles, key=lambda k:(-dimensions(*k)[1],k[0],k[1] or '')):
        w,h = dimensions(kind, mark)
        for row in shelves:
            if row[2] >= h+2*PAD and row[0]+w+2*PAD<=SIZE:
                break
        else:
            row=[0,sum(s[2] for s in shelves),h+2*PAD]
            shelves.append(row)
        if row[1]+row[2]>SIZE or w+2*PAD>SIZE:
            raise ValueError(f"Too many controls for one sheet: {row}")
        result.append((kind,mark,row[0]+PAD,row[1]+PAD,w,h))
        row[0]+=w+2*PAD
    return result


def ink(mark,w,h):
    """Print layer and selected key windows, drawn at four times the target size."""
    width,height=4*w,4*h
    canvas=Image.new('L',(width,height))
    lights=Image.new('L',(width,height))
    line=ImageDraw.Draw(canvas)
    pen=ImageDraw.Draw(lights)
    def text(word,x,y,rel,span=0.86):
        # Pillow's built-in outline font. No operating system font dependency.
        size=max(8,round(height*rel))
        font=ImageFont.load_default(size=size)
        advance=line.textlength(word,font=font)
        if advance > width*span:
            font=ImageFont.load_default(size=max(8,int(size*width*span/advance)))
        l,t,r,b=line.textbbox((0,0),word,font=font)
        line.text((width*x-(r+l)/2,height*y-(b+t)/2),word,255,font=font,
                  stroke_width=max(1,round((b-t)*.036)))
    key,_,name=(mark or '').partition(':')
    if key=='text':
        text(name,.5,.5,.55)
    elif key in ('key','lit'):
        text(name,.5,.583,.302 if len(name)>1 else .38)
        if key=='lit':
            pen.rounded_rectangle((.181*width,.091*height,.819*width,.166*height),
                                  radius=.021*height,fill=255)
    elif key=='group':
        name = name.split('-')[0]
        text(name,.5,.087 if mark=='group:DISPLAY' else .112,
             .087 if mark in ('group:DISPLAY','group:INTEGRAL') else .108,.65)
        if name=='INTEGRAL':
            for centre in (.253,.747):
                for number,angle in enumerate((-39,0,39),1):
                    t=math.radians(angle)
                    text(str(number),centre+.299*math.sin(t),.5-.232*math.cos(t),.055)
        margin=int(min(width,height)*.037)
        line.rounded_rectangle((margin,margin,width-margin,height-margin),
                               radius=margin,width=max(2,margin//6),outline=148)
        line.rectangle((.15*width,0,.85*width,.06*height),fill=0)
    elif key=='scale':
        for i in range(19):
            t=math.radians(-135+15*i)
            a=.381 if i%3==0 else .421
            line.line([(width*(.5+s*math.sin(t)),height*(.5-s*math.cos(t)))
                       for s in (a,.47)],fill=233 if i%3==0 else 192,width=11 if i%3==0 else 7)
        for i in (-1,1):
            line.ellipse(((.5+i*.305)*width-8,.779*height-8,
                          (.5+i*.305)*width+8,.779*height+8),fill=190)
    elif key in ('index','stripe'):
        line.rounded_rectangle((.44*width,0,.56*width,.422*height),radius=4,fill=245)
    elif key=='rail':
        for i in range(19):
            y=height*(.04+i*.051)
            line.line((width*(.09 if i%3==0 else .46),y,.95*width,y),fill=224,width=13 if i%3==0 else 7)
    elif key=='cheek':
        for x,y,a in ((.50,.515,11),(.72,.55,-48),(.277,.81,22),(.72,.89,-13)):
            t=math.radians(a)
            line.line([(width*(x+s*.029*math.cos(t)),height*(y+s*.029*math.sin(t))) for s in (-1,1)],fill=198,width=9)
    def mask(pic):
        return np.asarray(pic.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)/255.
    return mask(canvas),mask(lights)


def sample(kind,mark,w,h):
    # Repeatable break-up at three scales, with separate polish under the palm
    # and heels. The height map has no baked sunlight or ambient occlusion.
    seed=int.from_bytes(sha256(str((kind,mark)).encode()).digest()[:4],'big')
    rng=np.random.default_rng(seed)
    def noise(x,y):
        bits=rng.normal(0.,1.,(y,x)).astype('f')
        return np.asarray(Image.fromarray(bits).resize((w,h), Image.Resampling.BICUBIC))
    yy,xx=np.mgrid[0:h,0:w].astype('f')
    x=(xx+.5)/w
    y=(yy+.5)/h
    fine=rng.standard_normal((h,w),dtype='f')
    mid=noise(max(5,w//6),max(5,h//6))
    broad=noise(7,8)
    brush=noise(4,h)
    tone,r,m=SWATCH[kind]
    face=np.ones_like(x)
    scratch=np.zeros_like(x)
    contact=np.zeros_like(x)
    cut=np.zeros_like(x)
    printed,active=ink(mark,w,h)
    target=(mark or '').split(':')[0]
    if target in ('toe','heel','palm'):
        heel=target=='heel'
        palm=target=='palm'
        ux,uy=(.255,.43) if palm else (.47+rng.uniform(-.05,.05),.58 if heel else .68)
        contact=np.exp(-(((x-ux)/(.25 if palm else .30))**2+((y-uy)/.32)**2))
        contact*=np.clip(.92+.11*mid+.16*broad,0,1.2)
        if heel:
            # A dull insert with only a faint directional reflection.
            r, m = .57, .47
            tone=(65,73,77)
        # Scuffs are interrupted hairlines at the point of contact, biased
        # differently on the two sides. Leave the rest of the floor quiet.
        if not palm:
            drawing=Image.new('L',(w,h))
            g=ImageDraw.Draw(drawing)
            for _ in range(29 if heel else 11):
                cx,cy=rng.normal(ux,.148)*w,rng.normal(uy,.123)*h
                a=rng.normal((-1.21 if mark.endswith('L') else -1.9) if heel else .2,.55)
                length=rng.uniform(.012,.123)*w
                g.line([(cx+length*t*math.cos(a+.15*t),cy+length*t*math.sin(a+.15*t))
                        for t in (-.5,-.16,.20,.5)],fill=int(rng.integers(55,207)),width=1)
            scratch=(np.asarray(drawing,dtype='f')/255.)*np.clip(.64+.3*fine,0,1)
        else:
            # Subtle mould seam, interrupted by repeated hand contact.
            cut=np.exp(-((y-.865)/.0028)**2)*.74
            cut+=np.exp(-((x-.548)/.0021)**2)*.58
            cut+=np.exp(-((y-.752)/.0036)**2)*.24
            cut=np.clip(cut,0,1)*np.clip(1.-.44*contact,0,1)
    if target in ('fastener','slot'):
        s,c=math.sin(.61),math.cos(.61)
        a=(x-.5)*c+(y-.5)*s
        b=(y-.5)*c-(x-.5)*s
        cut=np.clip(1.45-(np.maximum(abs(a)*2.5,abs(b)*14))**3,0,1)
        if target=='fastener':
            cut=np.maximum(cut,np.clip(1.45-(np.maximum(abs(b)*3.6,abs(a)*14))**3,0,1))
        else:
            cut=(abs(b)<.07).astype('f')*.94
    if target=='groove':
        cut=np.clip(.58+.36*np.cos(x*math.pi*14),0,1)
    if target in ('key','lit'):
        cut=((abs(x-.5)<.34)&(y>.075)&(y<.183)).astype('f')*.77
        contact=np.exp(-(((x-.5)/.39)**2+((y-.47)/.39)**2))
    if target=='scale':
        contact=np.exp(-((np.hypot(x-.5,y-.5)-.36)/.048)**2)*.7
    colour=np.array(tone,dtype='f')*face[...,None]
    pigment=fine*(4.6 if kind=='rubber' else 2.3)+mid*1.3+broad*1.8
    if m>.4:
        pigment+=brush*(1.69 if target=='heel' else 3.9)
    if target in ('palm','toe','cheek'):
        pigment+=(mid*.67+fine*3.4-broad*.23)*(1-.46*contact)
    if target in ('key','lit','group','cheek','scale'):
        # Broken, narrow rubbing at the mould edge and an occasional fine nick.
        edge=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
        rub=np.exp(-((edge-.024)/.018)**2)*np.clip(.49+.35*broad+.26*mid+.16*fine,0,1)
        pigment+=rub*(7 if target=='group' else 17)
        contact+=.21*rub
    pigment+=scratch*(69 if target=='heel' else 59)+contact*(7 if target=='heel' else 4)
    colour=np.maximum(0.,colour+pigment[...,None])*(1.-cut[...,None]*.76)
    colour=colour*(1.-printed[...,None])+np.array([208,209,192])*printed[...,None]
    colour=colour*(1.-active[...,None])+np.array([85,158,118])*active[...,None]
    rough=r+.022*fine+.018*mid+.033*broad-.147*contact-.12*scratch+.13*cut
    if m>.4:
        rough+=(.015 if target=='heel' else .031)*brush
    rough=rough*(1-printed)+.48*printed
    metal=m*(1-printed)*(1.-cut)
    relief=128+fine*(13 if kind=='rubber' else 5)+mid*3+15*printed-95*cut-62*scratch
    light=printed*(.94 if target in ('key','lit','index') else .55)
    if target=='cheek':
        light*=.1
    light=np.maximum(light,active)
    def quantise(arr,levels):
        return (np.rint(np.clip(arr,0,255)/levels)*levels).clip(0,255).astype('uint8')
    return (quantise(colour,2),quantise(255*np.stack((face,rough,metal),axis=2),2),
            quantise(255*light,1),quantise(relief,4))


def author(folder):
    folder=folder.absolute()
    root=Path(__file__).resolve().parents[4]
    if folder.resolve()!=folder or not folder.is_relative_to(root/'.research'):
        raise ValueError('Use a new project .research subfolder for the texture sources')
    folder.mkdir(parents=True,exist_ok=False)
    layout=pack(controls().tiles())
    maps=[np.zeros((SIZE,SIZE,3),dtype='uint8') for _ in range(2)]
    maps+=[np.zeros((SIZE,SIZE),dtype='uint8') for _ in range(2)]
    for kind,tag,x,y,w,h in layout:
        for out,field in zip(maps,sample(kind,tag,w,h),strict=True):
            padding=[(PAD,PAD),(PAD,PAD)]+([(0,0)] if field.ndim==3 else [])
            out[y-PAD:y+h+PAD,x-PAD:x+w+PAD]=np.pad(field,padding,mode='edge')
    hashes={}
    for key,field in zip(FILES,maps,strict=True):
        dest=folder/(key+'.png')
        Image.fromarray(field).save(dest,compress_level=8)
        hashes[key]=sha256(dest.read_bytes()).hexdigest()
    (folder/'layout.json').write_text(json.dumps(dict(size=SIZE,pad=PAD,tiles=layout,
        files=hashes),indent=2)+'\n',encoding='utf8')
    print('C08 artwork',len(layout),'swatches,',len(maps),'packed sources')


if __name__=='__main__':
    author(Path(sys.argv[1]))
