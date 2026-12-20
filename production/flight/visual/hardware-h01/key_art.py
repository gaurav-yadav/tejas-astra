"""Author the UFCP legend, light guide and legend-plate masks. Project Python + Pillow."""
from math import sin,cos,pi
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageChops
from layout import placements,angles,plate_x,plate_names
from legends import legend,grain

fonts=Path('/System/Library/Fonts/Supplemental')
def font_shape(word,w,h,bold=True):
    face=ImageFont.truetype(str(fonts/('Arial Bold.ttf' if bold else 'Arial.ttf')),196)
    x,y,r,b=face.getbbox(word)
    a=Image.new('L',(r-x+8,b-y+8))
    ImageDraw.Draw(a).text((4-x,4-y),word,255,font=face)
    a=a.crop(a.getbbox())
    return a.resize((max(1,round(w)),max(1,round(h))),Image.Resampling.LANCZOS)

def cast(word,n):
    def line(points,thick=.531):
        d.line([at(*p)for p in points],width=round(thick*scale),fill=255,joint='curve')
    def paint(label,x,y,w,h):
        layer=font_shape(label,w*scale,h*scale)
        a,b=at(x,y)
        frame.paste(layer,(a-layer.width//2,b-layer.height//2),layer)
    def symbol(label,x,y,w,h):
        a,b=at(x,y)
        # Same original stroked marks on all single-digit/select keys.
        raw=Image.fromarray(legend(label,512))
        raw=raw.crop(raw.getbbox()).resize((round(w*scale),round(h*scale)),Image.Resampling.LANCZOS)
        frame.paste(raw,(a-raw.width//2,b-raw.height//2),raw)
    if word in angles:
        # Arrow glyph follows the rotation of the mould.
        return Image.fromarray(legend('up',n))
    if word in ('7','8 S','9','VAL','0','CAN','MFR','P','S'):
        return Image.fromarray(legend(word,n))
    size=n*3
    frame=Image.new('L',(size,size))
    scale=size/16
    at=lambda u,v:(round((u+8)*scale), round((8-v)*scale))
    d=ImageDraw.Draw(frame)
    if word=='bulb':
        d.arc([at(-1.98,2.63),at(1.98,-1.23)],141,403,255,width=round(.5*scale))
        line([(-1.41,-.47),(-.889,-1.81),(-.83,-3.13),(.83,-3.13),(.889,-1.81),(1.41,-.47)],.53)
        line([(-.8,-2.39),(.8,-2.39)],.33)
        for k in range(9):
            a=(k-1.4)*pi/5.2
            line([(r*cos(a),.67+r*sin(a))for r in (2.51,3.65)],.423)
    elif word=='exit':
        paint('D',-.71,0,3.22,3.74)
        line([(-3.45,0),(3.49,0)],.601)
        line([(1.69,1.01),(3.49,0),(1.69,-1.01)],.532)
    elif word=='cross':
        for sign in (-1,1):
            line([(-1.64,-1.78*sign),(1.64,1.78*sign)],.619)
        d.ellipse([at(-.65,.65),at(.65,-.65)],255)
    elif ' ' in word:
        a,b=word.split(' ')
        paint(a,0,2.29,1.93 if a=='1' else 2.667,3.514)
        if b in ['-','+']:
            line([(-1.213,-2.438),(1.213,-2.438)],.638)
            if b=='+':
                line([(0,-1.225),(0,-3.651)],.638)
        elif b=='N':
            symbol(b,0,-2.311,3.106,3.283)
        else:
            paint(b,0,-2.302,{'W':4.379,'E':2.69}[b],3.376)
    elif word in ('-','+'):
        line([(-1.32,0),(1.32,0)],.648)
        if word=='+':
            line([(0,-1.32),(0,1.32)],.648)
    elif word=='R':
        symbol('R',0,0,3.025,3.546)
    elif word=='5':
        paint(word,0,0,2.765,3.628)
    else:
        w={'SP':6.097,'WP':8.22,'PG':6.172,'BG':6.633,'NAF':9.23,'EQ':6.06,
           'RT1':8.132,'RT2':8.535,'LVV':8.436,'MAG':9.933,'B/SH':10.325}.get(word,9.195)
        paint(word,0,0,w,3.314 if len(word)<4 else 3.098)
    return frame.resize((n,n),Image.Resampling.LANCZOS)

def keypad(n=352):
    rng=np.random.default_rng(2038196)
    a=np.zeros((n*7,n*9,3),dtype=np.uint8)
    optics=Image.new('RGB',(n*9,n*7))
    x,y=np.meshgrid((np.arange(n)+.5)*16/n-8.,(np.arange(n)+.5)*16/n-8.)
    for r,c,word,shape,colour,rotation in placements():
        lens=cast(word,n)
        # Optical weight at pilot distance and in the close lightbox. Trim
        # part of a texel from each stroke before scattering the illumination.
        lens=Image.blend(lens,lens.filter(ImageFilter.MinFilter(3)),
                         .456 if word in angles else .714)
        optical=Image.merge('RGB',(
            lens.filter(ImageFilter.GaussianBlur(n*.0123)),
            lens.filter(ImageFilter.GaussianBlur(n*.033)),
            lens.filter(ImageFilter.GaussianBlur(n*.064))))
        optics.paste(optical,(n*c,n*r))
        d=np.hypot((x-rng.uniform(-1.4,1.22))*.89,y-rng.uniform(-1.27,1.003))
        pressure=np.exp(-(d/rng.uniform(3.18,4.41))**2)
        polish=np.clip(pressure*(rng.uniform(.56,1.)+.154*grain(rng,n,8)+.061*grain(rng,n,134)),0.,1.)
        fleck=grain(rng,n,311)
        dust=np.clip(fleck*.124+.078*grain(rng,n,153)+.036*grain(rng,n,7)-.193,0.,1.)
        for _ in range(rng.integers(1,6)):
            tx,ty=rng.uniform(-5.45,5.45,2)
            t=rng.uniform(-pi,pi)
            u,v=(x-tx)*cos(t)-(y-ty)*sin(t),(x-tx)*sin(t)+(y-ty)*cos(t)
            dust+=np.exp(-(u/rng.uniform(.19,.943))**2-(v/rng.uniform(.016,.052))**2)*(
                rng.uniform(.267,.629)+.188*fleck)
        a[r*n:(r+1)*n,c*n:(c+1)*n]=np.dstack((np.asarray(lens),
            np.uint8(np.round(polish*255)),np.uint8(np.round(dust.clip(0,1)*255))))
    return Image.fromarray(a),optics

def plate():
    # Only grouping rules, the small alphabet and the lower captions.
    n=3072
    scale=n/160
    maps=[Image.new('L',(n,n))for i in range(3)]
    def at(x,y):
        return round((x+80)*scale),round((70-y)*scale)
    def label(im,word,x,y,w,h,bold=True):
        tile=font_shape(word,w*scale,h*scale,bold)
        u,v=at(x,y)
        im.paste(tile,(u-tile.width//2,v-tile.height//2))
    def shape(cx,cy,w,h,r=2.16,th=.332):
        target=Image.new('L',(n,n))
        ImageDraw.Draw(target).rounded_rectangle([at(cx-w*.5,cy+h*.5),at(cx+w*.5,cy-h*.5)],
                 radius=round(r*scale),outline=255,width=round(th*scale))
        maps[0]=ImageChops.lighter(maps[0],target)
    shape(-48.18,50.5,48.28,15.13)
    shape(0.,50.5,48.59,15.13)
    shape(40.,50.5,32.16,15.13)
    # One stepped outline, with an inset for the zero. Keep the fine
    # alphabet line below its upper rail and lower rims inside the rule.
    def rounded(points,rad=2.152):
        path=[]
        for j,(x,y) in enumerate(points):
            a=np.array(points[j-1])
            b=np.array((x,y))
            c=np.array(points[(j+1)%len(points)])
            p=b+(a-b)*rad/np.linalg.norm(a-b)
            q=b+(c-b)*rad/np.linalg.norm(c-b)
            for t in np.linspace(0,1,17):
                path.append(at(*((1.-t)**2*p+2.*t*(1.-t)*b+t*t*q)))
        return path+[path[0]]
    profile=rounded([(-71.91,43.055),(-24.08,43.055),(-24.08,-37.24),
                     (-40.06,-37.24),(-40.06,-5.747),(-55.94,-5.747),
                     (-55.94,-37.24),(-71.91,-37.24)])
    line=ImageDraw.Draw(maps[0])
    line.line(profile,fill=255,width=6,joint='curve')
    line.line([at(-55.94,-18.672),at(-55.94,-19.893),at(-55.88,-20.09),at(-55.69,-20.61),
               at(-55.25,-21.016),at(-54.84,-21.127),at(-41.16,-21.127),at(-40.7,-20.998),
               at(-40.29,-20.61),at(-40.127,-20.047),at(-40.06,-19.79),at(-40.06,-18.672)],
               fill=255,width=6,joint='curve')
    shape(-48,-45.52,48.,16.28,1.97)
    shape(32,-45.52,80.,16.28,1.97)
    ImageDraw.Draw(maps[0]).line([at(-72,-54.32),at(72,-54.32)],fill=255,width=6)
    for i,word in enumerate(('ABC','DEF','GHI','JKL','MNO','PQR','STU','VWX','YZ')):
        label(maps[1],word,-64+16*(i%3),41.934-16*(i//3),5.34 if i!=8 else 3.83,1.461,False)
    for i,(word,x) in enumerate(zip(plate_names,plate_x)):
        label(maps[2],word,x,-57.63,13.13 if len(word)==4 else 10.22,3.126)
    return Image.merge('RGB',maps).filter(ImageFilter.GaussianBlur(.53))

def knobs(n=2048):
    a=Image.new('RGB',(n,n))
    unit=n/160.
    def pos(x,y):
        return round((x+80)*unit),round((-y+6)*unit)
    for i,(x,name) in enumerate(zip(plate_x,plate_names)):
        dx=(-7.961,-7.87,-9.33,-9.71,9.257,8.798)[i]
        for j,char in enumerate(name):
            if char=='/':continue
            width={'I':.319,'L':1.559,'F':1.661,'T':1.79}.get(char,1.89)
            tile=font_shape(char,width*unit,2.13*unit,False)
            u,v=pos(x+dx,-73.48+(len(name)*.5-.5-j)*3.049)
            a.paste((236,0,0),(u-tile.width//2,v-tile.height//2,
                               u-tile.width//2+tile.width,v-tile.height//2+tile.height),tile)
    d=ImageDraw.Draw(a)
    for i in range(2,5):
        for k in range(8):
            phi=(k*39-64)*pi/180
            if (i in (2,3) and cos(phi)<-.857) or (i==4 and cos(phi)>.857):
                continue
            d.line([pos(plate_x[i]+r*cos(phi),-73.9+r*sin(phi)) for r in (7.54,8.16)],
                   fill=(141,0,0),width=3)
    return a

if __name__=='__main__':
    import sys
    out=Path(sys.argv[1])
    mask,optics=keypad()
    mask.save(out/'key-moulds.png')
    optics.save(out/'light-guide.png')
    plate().save(out/'lightplate.png')
    knobs().save(out/'lower-type.png')
