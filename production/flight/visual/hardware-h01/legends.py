"""Original daylight key tops. Each cell covers 16 artist millimetres.
R = ink coverage, G = touch polish, B = ingrained marks. No font files.
"""
from math import cos, sin, pi
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

# Mostly monoline. The round numbers have slightly more weight on the verticals.
def arc(x, y, w, h, a=0, b=360):
    theta = np.linspace(a*pi/180, b*pi/180, 48)
    return [(x+w*cos(t), y+h*sin(t)) for t in theta]

def bez(*points):
    c = np.array(points, dtype=float)
    out = []
    for t in np.linspace(0, 1, 32):
        p = c.copy()
        while len(p)>1:
            p = (1-t)*p[:-1] + t*p[1:]
        out.append(tuple(p[0]))
    return out

# Strokes in em units, measured inward from the flat terminals.
alphabet = {
    '7': (.664, [[(-.04,.04),(.654,.04)] + bez((.654,.04),(.428,.33),(.255,.60),(.192,1.064))]),
    '8': (.695, [arc(.347,.232,.291,.242),arc(.347,.735,.346,.272)]),
    '9': (.695, [arc(.335,.322,.338,.332),bez((.672,.306),(.728,1.01),(.276,1.16),(.031,.845))]),
    '0': (.673, [arc(.336,.5,.335,.51)]),
    'S': (.762, [bez((.714,.2),(.582,-.148),(.008,-.005),(.013,.249)) +
                   bez((.013,.249),(.013,.575),(.732,.379),(.741,.733)) +
                   bez((.741,.733),(.748,1.042),(.131,1.139),(-.012,.771))]),
    'V': (.863, [[(-.02,-.046),(.375,.986),(.478,.986),(.875,-.046)]]),
    'A': (.874, [[(-.02,1.045),(.379,.016),(.493,.016),(.894,1.045)],[(.115,.692),(.754,.692)]]),
    'L': (.659, [[(0,-.072),(0,.982),(.731,.982)]]),
    'C': (.85, [arc(.45,.5,.45,.51,-32,-328)]),
    'N': (.774, [[(0,1.066),(0,.02),(.042,.02),(.729,.98),(.774,.98),(.774,-.065)]]),
    'M': (.941, [[(0,1.06),(0,.011),(.054,.011),(.445,.985),(.495,.985),(.891,.011),(.941,.011),(.941,1.067)]]),
    'F': (.684, [[(0,1.07),(0,.013),(.755,.013)],[(0,.472),(.621,.472)]]),
    'P': (.759, [[(0,1.064),(0,.014),(.38,.014)]+arc(.38,.283,.361,.269,-90,90)+[(0,.552)]]),
}
alphabet['R'] = (.801, alphabet['P'][1]+[[(.347,.554),(.48,.604),(.825,1.052)]])
keys = ('7', '8 S', '9', 'VAL', '0', 'CAN', 'MFR', 'up', 'P')

def legend(word, size):
    hi = size*4
    px = hi/16
    tile = Image.new('L', (hi, hi))
    D = ImageDraw.Draw(tile)
    def line(seq, thickness):
        D.line([((x+8)*px,(y+8)*px) for x,y in seq], fill=255,
               width=round(thickness*px), joint='curve')
    def typeword(s, y, target, weight, gap=.308, width=None):
        em = target/(1+weight)
        sep = [gap if pair not in ('VA','AL') else gap-.082 for pair in (s[k:k+2] for k in range(len(s)-1))]
        n = sum(alphabet[a][0] for a in s) + sum(sep)
        scale = (width-em*weight)/n if width else em
        x = -.5*n*scale
        for i, a in enumerate(s):
            w, strokes = alphabet[a]
            for path in strokes:
                line([(x+p*scale,y+(q-.5)*em) for p, q in path],em*weight)
            x += (w+(sep[i] if i+1<len(s) else 0))*scale
    if word=='up':
        # Arrow centred in the flared lower portion of the moulded triangle.
        D.polygon([((x+8)*px,(y+8)*px) for x,y in
                   [(0,-3.68),(1.28,-1.01),(.335,-1.26),(.335,3.88),
                    (-.335,3.88),(-.335,-1.26),(-1.28,-1.01)]],fill=255)
    elif word=='8 S':
        typeword('8',-2.386,3.54,.183)
        typeword('S', 2.405,3.40,.182)
    elif len(word)==3:
        typeword(word,0,3.13,.19,.335,9.61 if word=='MFR' else 9.11)
    else:
        typeword(word,0,3.69,.187)
    return np.asarray(tile.resize((size,size),Image.Resampling.LANCZOS))

def grain(rng,size,n):
    a = rng.standard_normal((n,n),dtype=np.float32)
    return np.asarray(Image.fromarray(a).resize((size,size),Image.Resampling.BICUBIC))

def generate(size=512):
    dest = np.empty((3*size,3*size,3),np.uint8)
    rng = np.random.default_rng(7009)
    y,x = (np.mgrid[:size,:size]+.5)*16/size - 8
    for i,text in enumerate(keys):
        r,c = divmod(i,3)
        # Polished off-centre by a fingertip. Separate frequencies for oil and grit.
        d = np.hypot((x-rng.uniform(-1.25,1.65))*.87,y-rng.uniform(-1.45,1.3))
        haze = grain(rng,size,8)
        speck = grain(rng,size,134)
        dust = grain(rng,size,354)
        g = np.exp(-np.square(d/rng.uniform(3.22,4.7))) * (1.05+.118*haze+.043*speck)
        g *= [.76,1.11,.56,.98,1.09,.79,.53,.83,.57][i]
        b = np.maximum(haze*.042 + speck*.078 + .116*dust - .21, 0)
        # Small interrupted scuffs left by contact, appearing on only a few keys.
        for _ in range([3,5,1,5,4,1,0,2,0][i]):
            tx,ty = rng.uniform(-5.75,5.75,2)
            a = rng.uniform(-pi,pi)
            u,v = (x-tx)*cos(a)-(y-ty)*sin(a),(y-ty)*cos(a)+(x-tx)*sin(a)
            b += (rng.uniform(.27,.89)+.18*dust+.13*speck)*np.exp(
                -np.square(u/rng.uniform(.16,.72))-np.square(v/rng.uniform(.022,.073)))
        dest[r*size:(r+1)*size,c*size:(c+1)*size] = np.dstack((
            legend(text,size),np.round(g.clip(0,1)*255),np.round(b.clip(0,1)*255)))
    return Image.fromarray(dest)

if __name__=='__main__':
    import sys
    generate().save(Path(sys.argv[1]),optimize=True)
