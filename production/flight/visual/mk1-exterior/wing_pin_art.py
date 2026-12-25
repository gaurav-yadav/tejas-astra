"""V73. Piecewise wear for the dotted return on the two fixed wings.

The occasional glints in the LA-5018 bank and f02530 set the contrast.
These are paint accents on existing faces, with estimated pigment and relief.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image


def tile(rng,i):
    # Keep each mark within the field of its existing octagonal face.
    y,x=np.mgrid[-16:16,-16:16].astype('f')+.5
    x=x/12.5+rng.uniform(-.042,.042)
    y=y/12.5+rng.uniform(-.042,.042)
    phi=rng.uniform(-np.pi,np.pi)
    dust=rng.normal(0,1,x.shape)
    r=np.hypot(x,y)+.011*dust
    glint=np.clip(.23+.83*np.cos(np.arctan2(y,x)-phi)+.10*dust,0,1)
    rim=np.exp(-((r-.60)/.129)**2)
    groove=np.exp(-((r-.414)/.108)**2)
    centre=np.clip((.48-r)/.14,0,1)
    wear=rng.uniform(.12,1.) if i%6 else .076
    flake=np.exp(-((r-.51)/.30)**2)*glint**3
    base=rng.uniform(102.,122.)+dust*3
    tone=base+(49+37*wear)*rim*glint+49*centre*wear+31*flake*wear-48*groove
    sheen=136+47*groove-64*rim*glint-54*centre*wear-42*flake+5*dust
    height=128+41*rim-59*groove-32*centre+3*dust
    return np.clip(np.stack([tone,sheen,height],axis=-1),0,255).round().astype('uint8')


def main(directory):
    boxes=np.empty((256,256,3),dtype='uint8')
    rng=np.random.default_rng(73125)
    for k in range(64):
        row,col=divmod(k,8)
        boxes[32*row:32*row+32,32*col:32*col+32]=tile(rng,k)
    Image.fromarray(boxes).save(directory/'V73-pins.png')


if __name__=='__main__':
    main(Path(sys.argv[1]))
