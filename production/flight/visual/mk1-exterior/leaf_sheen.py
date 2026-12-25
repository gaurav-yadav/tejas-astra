"""V62 • Local surface sheen on the two wide covers. No painted highlights."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image


def draw(art):
    with Image.open(art/'V60-feet.png') as im:
        assert im.mode=='RGB' and im.size==(2560,1920)
        p=np.asarray(im).copy()
    # Existing V2 UV positions of the two broad curving end faces.
    # Preserve the door ahead, the aft triangle and its raised joints.
    j=slice(600,1190)
    x=(np.arange(j.start,j.stop)[None,:]+.5)/1000.-2.56
    y=abs((np.arange(1920)[:,None]+.5)/1000.-.96)
    def ease(u):
        u=np.clip(u,0.,1.)
        return u*u*(3.-2.*u)
    mask=ease((x+1.926)/.215)*ease((-1.375-x)/.136)
    strip=ease((y-.265)/.097)*ease((.645-y)/.164)
    d=np.exp(-((y-.419)/.127)**2)
    # A restrained satin crown. Preserve the matte base around the rim.
    # Use the existing mottling to break the moving reflection slightly.
    wear=np.clip((p[:,j,0].astype(float)-164.)/29.,-.35,.28)
    strength=(48.+21.*d)*mask*strip*(1.+wear*.68)
    g=p[:,j,1]
    g[:]=np.clip(np.rint(g-strength),13,255).astype('uint8')
    Image.fromarray(p).save(art/'V62-sweep.png',compress_level=7)


if __name__=='__main__':draw(Path(sys.argv[1]))
