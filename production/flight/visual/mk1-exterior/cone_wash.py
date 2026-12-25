"""V66. A local variation under the nose in f20532 to f20535.

The stronger tone changes are visible on the underside of number 21.
Keep the weak earlier marks on top and both existing lines on the sides.
No grooves or complete stripes are implied by the footage.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from cone_paint import U,V,SIZE,FILE,smooth,wash


def finish(folder):
    with Image.open(folder/FILE) as source:
        assert source.size==(SIZE,SIZE) and source.mode=='RGBA'
        paints=np.array(source)
    # Wrap under the central UV seam. The top two thirds of the chart,
    # seen in the side and taxi views, keep their existing response.
    a=np.minimum(V,1.-V)
    mask=1.-smooth(.060,.162,a)
    rng=np.random.default_rng(660033)
    grain=wash(rng,38,97)
    mottle=wash(rng,24,43)
    streak=wash(rng,4,105)
    rub=np.zeros_like(grain)
    for loc,spread,opacity in ((.153,.00755,1.06),(.535,.00715,.90)):
        u=U-loc-.0018*wash(rng,5,17)
        bed=.78*np.exp(-.5*(u/spread)**2)+.22*np.exp(-.5*(u/(spread*2.32))**2)
        coverage=np.clip(.935+.133*wash(rng,5,21)+.086*grain,.45,1.12)
        rub+=opacity*bed*coverage
    # A short wash where the two pale finishes meet. No shadow line.
    base=np.exp(-((U-.042)/.063)**2)
    wear=np.clip(.89+.44*mottle+.17*grain,0,1.83)
    strength=mask*(1.-smooth(.61,.743,U))*smooth(.002,.016,U)
    colour=-26.*rub-4.1*base*wear+.86*grain+1.31*mottle+.63*streak
    gloss=15.*rub+6.8*base*wear-3.2*mottle+1.58*streak
    for i,value in enumerate((colour,gloss)):
        delta=np.rint(strength*value)
        paints[:,:,i]=np.clip(paints[:,:,i]+delta,0,255).astype(np.uint8)
    Image.fromarray(paints).save(folder/'V66-chalk.png',compress_level=7)


if __name__=='__main__':finish(Path(sys.argv[1]))
