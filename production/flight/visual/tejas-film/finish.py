"""Display-referred finish from the AgX PNGs. No external fonts or graphics.
Run from project root with Python, NumPy, Pillow and FFmpeg. See README.
"""
from pathlib import Path
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
import json
import os
import subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from cut import SHOTS,WIDTH,HEIGHT,N,FPS,INSIDE,UP,AIRCRAFT,ramp,FORMATION

ROOT=Path(os.environ.get('TEJAS_FILM_ROOT',Path.cwd())).resolve()
BASE=ROOT/'.research/tejas-film'
BY_FRAME=[s for s in SHOTS for _ in range(s.count)]
BY_INSERT=[s for s in FORMATION for _ in range(s.count)]

# Letter outlines in a 72 unit cap height. The slight rake follows the fin.
MARK=[
 (0,[(0,0),(85,0),(81,12),(48,12),(48,72),(33,72),(33,12),(0,12)]),
 (103,[(0,0),(76,0),(72,12),(15,12),(15,30),(65,30),(61,41),(15,41),(15,60),(77,60),(73,72),(0,72)]),
 (192,[(0,54),(15,54),(19,60),(50,60),(55,55),(55,0),(70,0),(70,60),(58,72),(11,72),(0,62)]),
 (276,[(0,72),(37,0),(53,0),(91,72),(74,72),(45,15),(17,72)]),
 (383,[(80,0),(76,12),(20,12),(15,17),(15,25),(20,30),(65,30),(78,42),(78,60),(65,72),(0,72),(5,60),(58,60),(63,55),(63,47),(58,42),(13,42),(0,30),(0,12),(13,0)])]
# Geometric small capitals for the one line below.
CAPS={
 'M':[[(0,16),(0,0),(7,10),(14,0),(14,16)]],
 'K':[[(0,0),(0,16)],[(12,0),(0,11)],[(5,6),(12,16)]],
 '1':[[(0,4),(5,0),(5,16)]],
 'F':[[(0,16),(0,0),(11,0)],[(0,8),(9,8)]],
 'I':[[(0,0),(0,16)]],
 'R':[[(0,16),(0,0),(9,0),(12,3),(12,6),(9,9),(0,9)],[(6,9),(12,16)]],
 'S':[[(12,0),(3,0),(0,3),(0,6),(2,8),(10,8),(12,10),(12,13),(9,16),(0,16)]],
 'T':[[(0,0),(14,0)],[(7,0),(7,16)]],
 'L':[[(0,0),(0,16),(11,16)]],
 'G':[[(13,0),(4,0),(0,4),(0,12),(4,16),(13,16),(13,8),(7,8)]],
 'H':[[(0,0),(0,16)],[(13,0),(13,16)],[(0,8),(13,8)]]}

@lru_cache(maxsize=6)
def lettering(w,h):
    # 4x sampling also keeps the smaller proof images readable.
    scale=w/1920
    osamp=max(4,round(4/scale))
    unit=scale*osamp
    layers=[]
    for layer in range(3):
        mask=Image.new('L',(round(507*unit),round(163*unit)))
        draw=ImageDraw.Draw(mask)
        def pts(xy):
            return [(round(x*unit),round(y*unit)) for x,y in xy]
        if layer==0:
            for dx,poly in MARK:
                draw.polygon(pts([(16+dx+x+(72-y)*.198,13+y) for x,y in poly]),fill=255)
        elif layer==1:
            # Isolated leading edge within the delta.
            draw.polygon(pts([(330,60),(353,60),(357,71),(322,71)]),fill=255)
        else:
            for word,x0,spacing in [('MK1',20,31.8),('FIRST',181,28.7),('LIGHT',342,30.7)]:
                for j,char in enumerate(word):
                    for path in CAPS[char]:
                        draw.line(pts([(1.21*x+x0+j*spacing+(6 if char=='I' else 0),1.28*y+115) for x,y in path]),
                                  width=round(unit*2.81),fill=255,joint='curve')
            draw.line(pts([(109,125),(151,125)]),width=round(unit*1.65),fill=255)
        layers.append(np.array(mask.resize((round(scale*507),round(scale*163)),
                                           Image.Resampling.LANCZOS),np.float32)/255.)
    return layers

def title(im,idx):
    t=(idx-SHOTS[-1].start)/FPS
    h,w=im.shape[:2]
    scale=w/1920.
    reveal=ramp(.13,1.11,t)
    # A soft graduated flag on the lens leaves the aircraft in sunlight.
    xx=np.arange(w,dtype=np.float32)/w
    cut=np.clip((.444-xx)/.263,0.,1.)
    cut=(.752*ramp(.04,.97,t)*cut*cut*(3-2*cut))[None,:,None]
    im*=1-cut
    im+=cut*np.array([.012,.042,.078],np.float32)
    if not reveal:
        return
    x,y=round(108*scale),round(261*scale)
    for mask,color,amount in zip(lettering(w,h),
                                [(1.,.986,.943),(1.,.577,.213),(.971,.974,.96)],
                                [reveal,ramp(.71,1.36,t),ramp(.89,1.64,t)]):
        region=im[y:y+mask.shape[0],x:x+mask.shape[1]]
        region+=(np.array(color,np.float32)-region)*(mask[:,:,None]*amount)

@lru_cache(maxsize=6)
def vignette(w,h):
    x=np.linspace(-1.,1.,w,dtype=np.float32)
    y=np.linspace(-1.,1.,h,dtype=np.float32)
    dist=x[None,:]**2+.68*y[:,None]**2
    return (dist*(.38+.27*dist))[:,:,None]

def glow(im,shot):
    """Small diffusion and the faint, narrow streak of bright runway lights."""
    h,w=im.shape[:2]
    scale=w/1920
    inner=shot in INSIDE
    lit=shot in ('pair','rotate','jetpipe','settle','home','short','coast','glint','company','break')
    small=(round(w/3),round(h/3))
    src=Image.fromarray((im*255.).clip(0.,255.).astype('uint8')).resize(small,Image.Resampling.BOX)
    s=np.asarray(src,dtype=np.float32)/255.
    peak=s.max(axis=2)
    t=.494 if inner else .778
    weight=np.maximum((peak-t)/(1.-t),0.)
    hot=Image.fromarray((s*(weight*255.)[:,:,None]).astype('uint8'))
    def diffusion(px):
        return np.array(hot.filter(ImageFilter.GaussianBlur(px*scale/3)),np.float32)
    fringe=diffusion(3.3)*.105+diffusion(21)*(.118 if inner else .1)
    if lit:
        line=hot.resize((max(4,small[0]//16),small[1]),Image.Resampling.BOX)
        streak=line.filter(ImageFilter.GaussianBlur(1.62*scale)).resize(small,Image.Resampling.BILINEAR)
        fringe+=np.array(streak,np.float32)*np.array([.087,.101,.124],np.float32)
    img=Image.fromarray(fringe.clip(0,255).astype('uint8')).resize((w,h),Image.Resampling.BILINEAR)
    return np.asarray(img,dtype=np.float32)/255.

def grade(im,idx,credits=True,insert=False,*,rgb48=False):
    """Input is float RGB with display values in 0..1."""
    h,w=im.shape[:2]
    shot=(BY_INSERT if insert else BY_FRAME)[idx].name
    inside=shot in INSIDE
    sky=shot in UP or insert
    bloom=glow(im,shot)
    r,g,b=im.transpose(2,0,1)
    lum=.2126*r+.7152*g+.0722*b
    # Keep detail in the carbon, shaded wheel housings and around the displays.
    a=lum*(1.-lum)
    curve=(a*(lum-.44)*(.21 if inside else .404)+(.011 if inside else .007)*(1.-lum))
    if inside:
        curve+=.088*a
    if insert:
        # Hold the chrome highlight on the glass against a warm, low sun.
        # Give the two more distant jets some separation from the haze.
        contrast=.237 if shot=='glint' else .353
        curve+=a*(contrast*(lum-.593)-.024)
    chroma=.02 if inside else .106 if sky else .081
    shadow=.96 if inside else 1.08
    warm=.49 if inside else .85 if sky else 1.13
    for k,ch in enumerate((r,g,b)):
        ch+=(ch-lum)*chroma+curve
        ch+=a*((1.-lum)*(-.031,.011,.042)[k]*shadow+lum*(.074,.013,-.038)[k]*warm)
    im*=1.-(.117 if inside else .153)*vignette(w,h)
    im+=bloom*(1.-.79*im)
    np.clip(im,0.,1.,out=im)
    if credits and shot=='home':
        title(im,idx)
    # Very fine monochrome dither on the 16-to-8 bit conversion.
    grain=np.random.default_rng(idx+619).standard_normal((h,w),dtype=np.float32)
    im+=(grain*(.00193+lum*(1-lum)*.0031))[:,:,None]
    fade=1. if insert else ramp(0,13,idx)*ramp(N-1,N-26,idx)
    if rgb48:
        # Preserve the floating-point grade through to the 10-bit edit master.
        return (im*(65535.*fade)+.5).clip(0.,65535.).astype('<u2')
    return Image.fromarray((im*(255.*fade)+.5).clip(0.,255.).astype('uint8'))

def develop(folder,destination,idx,draft=False,untitled=False,insert=False):
    src=folder/f'{idx:04d}.png'
    shot=(BY_INSERT if insert else BY_FRAME)[idx]
    info=json.loads(src.with_suffix('.json').read_text())
    if insert:
        assert info['device']=='CPU' and abs(info['frame']-shot.pose(idx))<.00001
    assert info['index']==idx and info['shot']==shot.name and info['source']==AIRCRAFT
    assert sha256(src.read_bytes()).hexdigest()==info['sha256']
    if draft:
        im=np.array(Image.open(src).convert('RGB'),np.float32)/255.
    else:
        assert info['blur' if insert else 'motion_blur'] and (info['width'],info['height'])==(WIDTH,HEIGHT)
        with src.open('rb') as file:
            assert file.read(25)[24]==16
        px=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(src),
                                   '-threads','1','-f','rawvideo','-pix_fmt','rgb48le','-'])
        im=np.frombuffer(px,dtype='<u2').reshape(HEIGHT,WIDTH,3).astype('f')/65535.
    out=grade(im,idx,not untitled,insert)
    tmp=destination/f'{idx:04d}.part.png'
    out.save(tmp,compress_level=2)
    tmp.replace(destination/src.name)

def run():
    parser=ArgumentParser()
    parser.add_argument('frames',nargs='*',help='Inclusive frame range, number, shot name or all')
    parser.add_argument('--src')
    parser.add_argument('--out')
    parser.add_argument('--formation',action='store_true',help='Print the new air-to-air shots only')
    parser.add_argument('--draft',action='store_true')
    parser.add_argument('--untitled',action='store_true')
    parser.add_argument('--again',action='store_true')
    a=parser.parse_args()
    src=BASE/(a.src or ('formationhd' if a.formation else 'negative'))
    dst=BASE/(a.out or ('formationpositive' if a.formation else 'graded'))
    sequence=FORMATION if a.formation else SHOTS
    limit=sequence[-1].stop
    assert BASE.resolve()==src.resolve().parent==dst.resolve().parent and src.resolve()!=dst.resolve()
    assert dst.name not in ('negative','formationhd')
    if dst.name in ('graded','formationpositive'):
        assert a.formation==(dst.name=='formationpositive') and not (a.draft or a.untitled)
    dst.mkdir(exist_ok=True)
    numbers=set()
    for arg in a.frames or ['all']:
        if arg=='all':
            numbers.update(range(limit))
        elif arg[0].isdigit():
            first,_,last=arg.partition('-')
            numbers.update(range(int(first),int(last or first)+1))
        else:
            shot=next(s for s in sequence if s.name==arg)
            numbers.update(range(shot.start,shot.stop))
    assert numbers and min(numbers)>=0 and max(numbers)<limit
    for idx in sorted(numbers):
        if not a.again and (dst/f'{idx:04d}.png').is_file():
            continue
        if a.draft and not (src/f'{idx:04d}.json').is_file():
            continue
        develop(src,dst,idx,a.draft,a.untitled,a.formation)
        print('Print',idx,flush=True)

if __name__=='__main__':
    run()
